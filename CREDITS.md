# Crédits & Remerciements

Projet de traduction française pour **Jack Bros.** (Virtual Boy, Atlus, 1995).

<br/>

---

## Traduction & Romhacking

- **[chenetulipe](https://github.com/chenetulipe)** : Rétro-ingénierie de la ROM, cartographie des textes, résolution du bug d'affichage du dièse, développement des outils (tool et patcher web) et traduction française.

<br/>

---

## Atlus

Merci aux équipes d'**Atlus** pour la création de ce jeu culte en 1995 sur Virtual Boy :

- **Kazuma Kaneko** : créateur et character designer des trois frères Jack (Jack Frost, Jack Lantern, Jack Skelton).
- L'équipe de développement originale d'**Atlus R&D1** (Japon, 29/09/1995).
- L'équipe de localisation d'**Atlus USA** pour l'adaptation américaine originale (Octobre 1995).

<br/>

---

## Travaux antérieurs & Romhacking

Ce projet s'appuie sur les travaux historiques de la communauté romhacking Virtual Boy :

- **KR155E** : Auteur de la traduction allemande *Jack Bros. German Translation Hack v1.00* (2005).
- **Max1323** : Auteur de la traduction espagnole *Jack Bros. Traducción al Español Ver. 1.0* (14/12/2019).
- **Parasyte** : Pour son travail pionnier de reverse-engineering et l'intégration du Debug Mode sur Jack Bros.
- La communauté **[Planet Virtual Boy](https://www.planetvb.com/)** pour la documentation technique sur la console et ses composants.

<br/>

---

## Émulateurs

Merci aux développeurs pour leurs émulateurs qui permettent de faire revivre le Virtual Boy aujourd'hui :

- **Ryphecha** et l'équipe [Mednafen](https://mednafen.github.io/).
- L'équipe [RetroArch](https://www.retroarch.com/) et le core [Beetle VB](https://docs.libretro.com/library/beetle_vb/).
- **skyfloogle** pour l'émulateur 3DS [Red-Viper](https://github.com/skyfloogle/red-viper).
- **CidVonHighwind** pour l'émulateur VR [VirtualBoyGo](https://github.com/CidVonHighwind/VirtualBoyGo) (Meta Quest, via SideQuest).

<br/>

---

## Outils tiers embarqués

Le patcher web du dossier `patcher/` embarque **xdelta3**, l'outil de patch différentiel créé par **Joshua MacDonald** ([xdelta](https://github.com/jmacd/xdelta)), ici compilé en WebAssembly. Il s'exécute entièrement côté navigateur. Ce composant reste soumis à sa propre licence, distincte de celles de ce dépôt.

Le patcher web embarque, sous `patcher/vendor/` et avec des versions épinglées, les composants suivants, de sorte qu'il fonctionne hors ligne et sans dépendre d'un service tiers :

| Composant | Version | Licence | Fichier de licence |
|---|---|---|---|
| [Tailwind CSS](https://tailwindcss.com/) (CSS précompilé) | 3.4.17 | MIT | [patcher/vendor/tailwind/LICENSE](./patcher/vendor/tailwind/LICENSE) |
| [Lucide](https://lucide.dev/) (icônes) | 1.91.0 | ISC | [patcher/vendor/lucide/LICENSE](./patcher/vendor/lucide/LICENSE) |
| [Outfit](https://github.com/Outfitio/Outfit-Fonts) (police) | — | SIL OFL 1.1 | [patcher/vendor/outfit/OFL.txt](./patcher/vendor/outfit/OFL.txt) |

Le détail de ces fichiers est dans [patcher/vendor/README.md](./patcher/vendor/README.md).

L'interface de l'outil de recompilation (`tool/dist`) charge encore ces bibliothèques depuis leurs CDN respectifs : elle n'est pas concernée par cet embarquement et nécessite une connexion.

<br/>

---

## Avertissement légal

Ce projet est une initiative amateur bénévole réalisée à des fins de préservation et d'accessibilité.  
Aucune ROM originale sous copyright n'est fournie dans ce dépôt.  
Le code est sous [GPL-3.0](./LICENSE), la traduction sous [CC BY-NC-SA 4.0](./LICENSE-TRADUCTION).  
Jack Bros., Jack Frost, Shin Megami Tensei et leurs logos sont des marques déposées d'**Atlus / Sega**.
