# -*- coding: utf-8 -*-
"""
Vérificateur du patcher web, hors ligne, sans ROM ni dépendance.

    python tool/verifier_patcher.py [--racine <dossier patcher>]

Le patcher doit fonctionner sans réseau : bibliothèques et police sont
copiées dans patcher/vendor/. Ce script contrôle, en ne lisant que des
fichiers de patcher/ :

  1. aucune ressource externe (script, image, feuille de style, @import) ;
  2. chaque fichier local référencé existe ;
  3. versions épinglées (lucide, tailwind) et licences présentes ;
  4. liens GitHub pointant vers le bon dépôt ;
  5. tailwind.css contient toutes les classes utilisées (sinon, le
     reconstruire : voir patcher/_src/README.md) ;
  6. chaque icône lucide utilisée existe dans lucide.min.js.
"""

import argparse
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

# La console Windows n'est pas en UTF-8 par défaut : sans cela, les accents
# de ce rapport sortent en charabia.
try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except (AttributeError, ValueError):
    pass

ROOT = Path(__file__).resolve().parent.parent
PATCHER = ROOT / 'patcher'

DEPOT = 'github.com/Grimoire-du-Coeur/JackBros-FR-VB'
VERSION_LUCIDE = 'lucide v1.91.0'
VERSION_TAILWIND = 'tailwindcss v3.4.17'
LICENCES = ('vendor/lucide/LICENSE', 'vendor/tailwind/LICENSE', 'vendor/outfit/OFL.txt')

# Classes utilisées mais volontairement absentes de tailwind.css :
#   group   : marqueur Tailwind (sert aux variantes group-hover), sans règle ;
#   dark    : marqueur de mode sombre sur <html>, sans règle propre ;
#   spinner : utilisée dans le JS mais jamais définie (antérieur, hors sujet).
CLASSES_TOLEREES = {'group', 'dark', 'spinner'}

BALISES_SRC = {'script', 'img', 'source', 'iframe'}


def lire(chemin):
    return Path(chemin).read_text(encoding='utf-8')


class Analyseur(HTMLParser):
    """Collecte ressources, classes, icônes, liens, <style> et <script>."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ressources = []  # (balise, attribut, valeur)
        self.classes = []
        self.icones = []
        self.liens_a = []
        self.styles = []
        self.scripts = []
        self._dans = None

    def handle_starttag(self, tag, attrs):
        d = {k: (v or '') for k, v in attrs}
        if tag in BALISES_SRC and 'src' in d:
            self.ressources.append((tag, 'src', d['src']))
        if tag == 'link' and 'href' in d:
            self.ressources.append((tag, 'href', d['href']))
        if tag == 'a' and 'href' in d:
            self.liens_a.append(d['href'])
        if 'class' in d:
            self.classes.extend(d['class'].split())
        if 'data-lucide' in d:
            self.icones.append(d['data-lucide'])
        if tag in ('style', 'script'):
            self._dans = tag
            (self.styles if tag == 'style' else self.scripts).append('')

    def handle_endtag(self, tag):
        if tag == self._dans:
            self._dans = None

    def handle_data(self, data):
        if self._dans == 'style':
            self.styles[-1] += data
        elif self._dans == 'script':
            self.scripts[-1] += data


def analyser(html):
    a = Analyseur()
    a.feed(html)
    return a


def est_externe(valeur):
    v = valeur.strip().lower()
    return v.startswith(('http:', 'https:', '//'))


def est_locale(valeur):
    v = valeur.strip()
    return (
        bool(v)
        and not est_externe(v)
        and not v.startswith(('#', 'data:', 'mailto:', 'javascript:', 'blob:'))
    )


def css_externe(css):
    """Motifs interdits dans une feuille de style."""
    return [m for m in ('@import', 'url(http') if m in css.replace(' ', '') or m in css]


def urls_css(css):
    out = []
    for m in re.finditer(r'url\(\s*([\'"]?)(.*?)\1\s*\)', css):
        out.append(m.group(2))
    return out


def classes_js(js):
    """Jetons de classe tirés du JS : classList.*, className =, et
    class="..." dans les gabarits."""
    out = []
    for m in re.finditer(r'classList\.(?:add|remove|replace|toggle)\(([^)]*)\)', js):
        for s in re.finditer(r'([\'"])(.*?)\1', m.group(1)):
            out.extend(s.group(2).split())
    for m in re.finditer(r'className\s*=\s*([\'"])(.*?)\1', js):
        out.extend(m.group(2).split())
    for m in re.finditer(r'class=(["\'])(.*?)\1', js):
        out.extend(m.group(2).split())
    return [t for t in out if '${' not in t]


def classes_definies(css):
    """Sélecteurs de classe d'une feuille, échappements CSS résolus."""
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    defs = set()
    i, n = 0, len(css)
    while i < n:
        if css[i] != '.':
            i += 1
            continue
        i += 1
        jeton = ''
        while i < n:
            c = css[i]
            if c == '\\' and i + 1 < n:
                m = re.match(r'[0-9a-fA-F]{1,6}[ \t\n]?', css[i + 1 :])
                if m:
                    jeton += chr(int(m.group(0).strip(), 16))
                    i += 1 + len(m.group(0))
                else:
                    jeton += css[i + 1]
                    i += 2
            elif c.isalnum() or c in '_-':
                jeton += c
                i += 1
            else:
                break
        if jeton:
            defs.add(jeton)
    return defs


def nom_pascal(nom):
    return ''.join(p[:1].upper() + p[1:] for p in nom.split('-'))


def icone_presente(nom, lucide_js):
    return (
        re.search(
            r'(?<![A-Za-z0-9_$])%s(?![A-Za-z0-9_$])' % re.escape(nom_pascal(nom)),
            lucide_js,
        )
        is not None
    )


def icones_js(js):
    return re.findall(
        r'setAttribute\(\s*[\'"]data-lucide[\'"]\s*,\s*'
        r'[\'"]([^\'"]+)[\'"]',
        js,
    )


def liens_github_invalides(liens):
    return [h for h in liens if 'github.com' in h and DEPOT.lower() not in h.lower()]


def verifier(patcher):
    """Retourne (erreurs, lignes_ok) pour un dossier patcher donné."""
    erreurs, oks = [], []
    chemin_html = patcher / 'index.html'
    if not chemin_html.is_file():
        return ['index.html introuvable dans %s' % patcher], oks
    html = lire(chemin_html)
    a = analyser(html)
    js = '\n'.join(a.scripts)
    css_vendor = sorted((patcher / 'vendor').glob('**/*.css'))

    # ---- 1 : ressources externes ----------------------------------------
    n0 = len(erreurs)
    for tag, attr, val in a.ressources:
        if est_externe(val):
            erreurs.append('ressource externe : <%s %s="%s">' % (tag, attr, val))
    for css, nom in [(c, 'index.html <style>') for c in a.styles] + [
        (lire(p), str(p.relative_to(patcher))) for p in css_vendor
    ]:
        for motif in css_externe(css):
            erreurs.append('%s contient "%s"' % (nom, motif))
    if len(erreurs) == n0:
        oks.append('aucune ressource externe')

    # ---- 2 : fichiers locaux --------------------------------------------
    n0 = len(erreurs)
    base = patcher.resolve()

    def exige(ref, dossier, origine):
        ref = ref.split('#')[0].split('?')[0]
        cible = (dossier / ref).resolve()
        if base != cible and base not in cible.parents:
            erreurs.append('%s : %s sort de patcher/' % (origine, ref))
        elif not cible.is_file():
            erreurs.append('%s : fichier manquant %s' % (origine, ref))

    for tag, attr, val in a.ressources:
        if est_locale(val):
            exige(val, patcher, '<%s %s>' % (tag, attr))
    for p in css_vendor:
        for u in urls_css(lire(p)):
            if est_locale(u):
                exige(u, p.parent, p.name)
    if './xdelta3.worker.js' in js:
        exige('./xdelta3.worker.js', patcher, 'JS')
    if len(erreurs) == n0:
        oks.append('toutes les ressources locales existent')

    # ---- 3 : versions et licences ---------------------------------------
    n0 = len(erreurs)
    for rel, attendu in (
        ('vendor/lucide/lucide.min.js', VERSION_LUCIDE),
        ('vendor/tailwind/tailwind.css', VERSION_TAILWIND),
    ):
        p = patcher / rel
        if not p.is_file():
            erreurs.append('%s manquant' % rel)
        elif attendu not in lire(p):
            erreurs.append('%s ne contient pas "%s"' % (rel, attendu))
    for rel in LICENCES:
        p = patcher / rel
        if not p.is_file() or p.stat().st_size == 0:
            erreurs.append('licence absente ou vide : %s' % rel)
    if '@latest' in html:
        erreurs.append('index.html contient "@latest"')
    if len(erreurs) == n0:
        oks.append(
            'versions épinglées (%s, %s) et licences présentes'
            % (VERSION_LUCIDE, VERSION_TAILWIND)
        )

    # ---- 4 : liens GitHub -----------------------------------------------
    n0 = len(erreurs)
    if 'chenetulipe/P2-FR-IS-PSP' in html:
        erreurs.append('index.html référence encore chenetulipe/P2-FR-IS-PSP')
    for h in liens_github_invalides(a.liens_a):
        erreurs.append('lien GitHub hors du dépôt %s : %s' % (DEPOT, h))
    if len(erreurs) == n0:
        oks.append('liens GitHub corrects')

    # ---- 5 : fraîcheur de tailwind.css ----------------------------------
    p = patcher / 'vendor/tailwind/tailwind.css'
    if p.is_file():
        definies = classes_definies(lire(p))
        for c in a.styles:
            definies |= classes_definies(c)
        utilisees = set(a.classes) | set(classes_js(js))
        manquantes = sorted(utilisees - definies - CLASSES_TOLEREES)
        if manquantes:
            erreurs.append(
                'classes absentes de tailwind.css : %s. '
                'Reconstruire la feuille : voir patcher/_src/README.md'
                % ', '.join(manquantes)
            )
        else:
            oks.append('tailwind.css couvre les %d classes utilisées' % len(utilisees))

    # ---- 6 : icônes lucide ----------------------------------------------
    p = patcher / 'vendor/lucide/lucide.min.js'
    if p.is_file():
        lucide = lire(p)
        noms = sorted(set(a.icones) | set(icones_js(js)))
        absentes = [n for n in noms if not icone_presente(n, lucide)]
        if absentes:
            erreurs.append(
                'icônes absentes de lucide.min.js : %s' % ', '.join(absentes)
            )
        else:
            oks.append('les %d icônes lucide existent' % len(noms))
    return erreurs, oks


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[1])
    parser.add_argument(
        '--racine',
        default=str(PATCHER),
        help='dossier patcher à contrôler (défaut : patcher/)',
    )
    args = parser.parse_args()
    patcher = Path(args.racine).resolve()

    print('Vérification du patcher : %s\n' % patcher)
    erreurs, oks = verifier(patcher)
    for o in oks:
        print('  ok   %s' % o)
    for e in erreurs:
        print('  ERREUR %s' % e)
    print('\n' + '-' * 62)
    if erreurs:
        print('%d problème(s).' % len(erreurs))
        return 1
    print('Patcher valide.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
