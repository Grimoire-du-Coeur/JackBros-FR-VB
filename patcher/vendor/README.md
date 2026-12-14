# Dépendances tierces du patcher (vendorisées)

Ce dossier contient les ressources tierces utilisées par `patcher/index.html`, copiées telles
quelles dans le dépôt. Le patcher fonctionne ainsi hors ligne et n'est plus exposé aux
changements d'un CDN ou d'une version « latest » en amont : ce que l'on teste est ce que l'on
publie. Aucune donnée de jeu ni ROM n'est présente ici.

## Composants

| Composant | Version | Licence | Source amont | Fichier de licence |
|---|---|---|---|---|
| Tailwind CSS (CSS précompilé) | 3.4.17 | MIT | https://github.com/tailwindlabs/tailwindcss | `./tailwind/LICENSE` |
| Lucide (build UMD minifié) | 1.91.0 | ISC | https://unpkg.com/lucide@1.91.0/dist/umd/lucide.min.js | `./lucide/LICENSE` |
| Outfit (police, Google Fonts) | v15 | SIL OFL 1.1 | Google Fonts, fichiers woff2 `latin` et `latin-ext` servis par `fonts.gstatic.com` | `./outfit/OFL.txt` |

Précisions :

- `tailwind/tailwind.css` n'est pas un fichier amont : il est généré à partir de
  `patcher/_src/` (voir « Reconstruire le CSS Tailwind » ci-dessous).
- `outfit/outfit.css` est écrit à la main (déclarations `@font-face` avec `unicode-range`
  reprises de la feuille Google Fonts, `src` pointant vers les woff2 locaux).

## Empreintes SHA-256

Calculées avec `sha256sum` sur les fichiers tels qu'ils sont sur le disque.

| Fichier | SHA-256 |
|---|---|
| `tailwind/tailwind.css` | `5aa7d067103f68cd804b98f294adfadaee78de1c2f47ceb773426849f5d5b406` |
| `tailwind/LICENSE` | `60e0b68c0f35c078eef3a5d29419d0b03ff84ec1df9c3f9d6e39a519a5ae7985` |
| `lucide/lucide.min.js` | `a620cfdf8e2883a46215b22d432475f5d10950eea12e6324733e70b2fbcb964b` |
| `lucide/LICENSE` | `b495047bd93a9b06913511076f504daba17d5bbeb3e0650f3bb53a4220329c57` |
| `outfit/outfit.css` | `59ca9637352e87d35dfd63fc434a8e08e09cef5debfc0c70702a14847c1be838` |
| `outfit/outfit-latin.woff2` | `6c18d579fd87c3776be068b762cbc83fde3acb543d49eabd3ade842eb987e887` |
| `outfit/outfit-latin-ext.woff2` | `0f53d1c03b3918d744a843b5039001ee31695ca1e255e3914188df81beb461e9` |
| `outfit/OFL.txt` | `c676351bf8576b9aba743cd5eaa8c0e7ee0d51f805d720447b4df4ddb6a2e416` |

Pour vérifier :

```
cd patcher/vendor
sha256sum tailwind/* lucide/* outfit/*
```

### Fins de ligne

Les fichiers texte (`.css`, `.js`, `LICENSE`, `OFL.txt`) sont en LF sur le disque, et les hashes
ci-dessus correspondent à ces octets. Le dépôt n'a pas de `.gitattributes` ; avec
`core.autocrlf=true` (réglage Git de certains postes Windows), un checkout peut convertir ces
fichiers en CRLF et changer leurs empreintes. Sous Linux (CI) et avec `autocrlf` désactivé, les
octets sont identiques à ceux d'ici. Les `.woff2` sont binaires et ne sont jamais convertis. En
cas d'écart sur un poste Windows, comparer après `tr -d '\r'` avant de conclure à une altération.

## Reconstruire le CSS Tailwind

Depuis la racine du dépôt :

```
npx --yes tailwindcss@3.4.17 -c patcher/_src/tailwind.config.js -i patcher/_src/tailwind.input.css -o patcher/vendor/tailwind/tailwind.css
```

Détails et quand reconstruire : `patcher/_src/README.md`. Mettre ensuite à jour l'empreinte de
`tailwind/tailwind.css` dans le tableau ci-dessus.

## Procédure de mise à jour

### Lucide

1. Télécharger la version épinglée voulue : `https://unpkg.com/lucide@<version>/dist/umd/lucide.min.js`
   (jamais `latest`), et récupérer le `LICENSE` de cette version.
2. Vérifier que tous les noms d'icônes utilisés dans `patcher/index.html` (attributs
   `data-lucide` et noms passés à Lucide en JavaScript) existent encore dans la nouvelle version :
   un nom renommé ou supprimé donne une icône vide.
3. Mettre à jour la chaîne de version attendue dans `tool/verifier_patcher.py`, la version dans
   le tableau des composants et le fichier `lucide/LICENSE` si besoin.
4. Lancer `python tool/verifier_patcher.py`, contrôler visuellement le patcher, puis mettre à jour
   les empreintes ci-dessus.

### Police Outfit

1. Récupérer la feuille CSS Google Fonts
   (`https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap`) avec
   un User-Agent de Chrome récent : sans lui, Google ne renvoie pas du woff2 variable.
2. Télécharger les woff2 des blocs `latin` et `latin-ext` vers `outfit/outfit-latin.woff2` et
   `outfit/outfit-latin-ext.woff2`.
3. Reporter les `unicode-range` éventuellement modifiés dans `outfit/outfit.css` et mettre à
   jour le numéro de version dans son commentaire d'en-tête. Reprendre le texte de licence si
   Google Fonts le change (`outfit/OFL.txt`).
4. Contrôler le rendu, puis mettre à jour les empreintes ci-dessus.

## Suivi des mises à jour

Dependabot ne suit pas ces fichiers (il ne lit ni `package.json` ni manifeste pour ce dossier) :
toute montée de version est manuelle, selon les procédures ci-dessus.
