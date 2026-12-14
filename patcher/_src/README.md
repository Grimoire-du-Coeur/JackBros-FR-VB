# Sources de build du CSS du patcher

Ce dossier contient les sources qui permettent de regénérer `patcher/vendor/tailwind/tailwind.css`,
la feuille de style Tailwind précompilée utilisée par `patcher/index.html` (le patcher fonctionne
ainsi hors ligne, sans le CDN Play de Tailwind).

## Reconstruire le CSS

Depuis la racine du dépôt :

```
npx --yes tailwindcss@3.4.17 -c patcher/_src/tailwind.config.js -i patcher/_src/tailwind.input.css -o patcher/vendor/tailwind/tailwind.css
```

Supprimer ensuite ce que `npx` a pu créer dans le dépôt (`node_modules/`, `package.json`, `package-lock.json`).

## Quand reconstruire

Toute classe ajoutée ou modifiée dans `patcher/index.html` (y compris les classes présentes dans
des chaînes JavaScript) impose une reconstruction. Sinon, `tool/verifier_patcher.py` échoue.

## Version

Tailwind est figé en 3.4.17, la version servie par le CDN Play. Ne pas passer à la v4 sans avoir
revérifié l'équivalence visuelle du patcher.
