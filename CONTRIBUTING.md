# Contribuer

Merci de votre aide. Ce fichier ne répète pas les autres documents : il indique où agir et quelles commandes lancer.

## Signaler une erreur de texte

Utilisez le formulaire « Erreur de texte » : [ouvrir une issue](https://github.com/Grimoire-du-Coeur/JackBros-FR-VB/issues/new/choose).

## Corriger une ligne

Tous les textes sont dans [`traduction/JackBros_FR.json`](./traduction/JackBros_FR.json) : 142 entrées avec les champs `id`, `offset`, `slot_size`, `font`, `texte_orig` et `texte_fr`. Ne modifiez que `texte_fr`. Les détails sont dans [DOCUMENTATION.md](./DOCUMENTATION.md) :

- pas d'accents ;
- pas de tiret dans la police 1 (il s'affiche comme un dièse) ;
- ne pas dépasser `slot_size`, conserver la longueur des pages partagées (48 entrées) et respecter les balises `\n`, `<PAGE>` et `<END>`.

## Vérifier

Depuis la racine du dépôt, sans ROM :

```
python tool/verifier_traduction.py
python tool/test_core_engine.py
python tool/verifier_patcher.py
```

Pour le code Python de `tool/` :

```
python -m pip install -r tool/requirements-dev.txt
ruff check tool
ruff format tool
```

La configuration est dans `ruff.toml`. L'intégration continue rejoue toutes ces vérifications sur chaque PR.

## Tester en jeu

Lancez `start.bat` avec votre propre ROM, comme décrit dans la [Méthode 2 du README](./README.md#méthode-2--recompiler-depuis-les-sources).

## Patcher

Pour les ressources embarquées du patcher, voir [patcher/vendor/README.md](./patcher/vendor/README.md) et [patcher/_src/README.md](./patcher/_src/README.md).

## Règles

- Ne jamais ajouter de ROM ni de patch binaire dans une PR : `.gitignore` et la CI les rejettent.
- Licences : code sous GPL-3.0, traduction sous CC BY-NC-SA 4.0 (voir la section [Licence](./README.md#licence) du README).
