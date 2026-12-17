# Color Marker Manager — DaVinci Resolve Studio

![Python](https://img.shields.io/badge/Python-3.6%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![DaVinci Resolve](https://img.shields.io/badge/DaVinci%20Resolve-18%20%7C%2019%20%7C%2020-E5A93C?style=for-the-badge)
![Platform](https://img.shields.io/badge/ OS-Windows%20%7C%20macOS%20%7C%20Linux-28282E?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-1FB558?style=for-the-badge)

![Aperçu de l'interface](assets/preview.png)



Un gestionnaire de marqueurs avancé avec interface flottante pour \*\*DaVinci Resolve\*\*, conçu pour accélérer le montage, l'étalonnage et le suivi des retours clients timecodés.



\---



\## Prérequis et Installation



\### 1. Prérequis logiciels

\* \*\*DaVinci Resolve Studio\*\* (recommandé pour le scripting externe) ou \*\*DaVinci Resolve\*\* (lancement depuis le menu interne \*Workspace > Scripts\*).

\* \*\*Python 3.x\*\* (versions 3.6 à 3.12 recommandées) installé sur votre machine, avec la bibliothèque standard `tkinter` activée (incluse par défaut sur Windows et macOS).



\### 2. Activer le scripting dans DaVinci Resolve

1\. Ouvrez \*\*DaVinci Resolve\*\*.

2\. Allez dans \*\*DaVinci Resolve > Préférences > Système > Général\*\*.

3\. Réglez \*\*External scripting using\*\* sur \*\*Local\*\*.

4\. Cliquez sur \*\*Enregistrer\*\* et redémarrez DaVinci Resolve.



\### 3. Où copier le script (selon votre système d'exploitation)

Pour lancer l'outil directement depuis le menu \*\*Workspace > Scripts > Utility\*\* de DaVinci Resolve, copiez le fichier `ColorMarkerManager.py` dans l'un des dossiers suivants :



\#### Windows

\* \*\*Pour tous les utilisateurs (recommandé) :\*\*

&#x20; `C:\\ProgramData\\Blackmagic Design\\DaVinci Resolve\\Fusion\\Scripts\\Utility\\`

\* \*\*Pour l'utilisateur actuel uniquement :\*\*

&#x20; `%APPDATA%\\Blackmagic Design\\DaVinci Resolve\\Support\\Fusion\\Scripts\\Utility\\`



\#### macOS

\* \*\*Pour tous les utilisateurs (recommandé) :\*\*

&#x20; `/Library/Application Support/Blackmagic Design/DaVinci Resolve/Fusion/Scripts/Utility/`

\* \*\*Pour l'utilisateur actuel uniquement :\*\*

&#x20; `\~/Library/Application Support/Blackmagic Design/DaVinci Resolve/Fusion/Scripts/Utility/`



\#### Linux

\* \*\*Pour tous les utilisateurs (recommandé) :\*\*

&#x20; `/opt/resolve/Fusion/Scripts/Utility/` \*(ou `/home/resolve/Fusion/Scripts/Utility/` selon votre distribution)\*

\* \*\*Pour l'utilisateur actuel uniquement :\*\*

&#x20; `\~/.local/share/DaVinciResolve/Fusion/Scripts/Utility/`



\*(Note : Si le sous-dossier `Utility` n'existe pas, créez-le manuellement).\*



\### 4. Lancement de l'outil

\* \*\*Méthode A — Depuis DaVinci Resolve (recommandé) :\*\*

&#x20; Ouvrez votre projet, puis allez dans la barre de menu supérieure : \*\*Workspace > Scripts > Utility > ColorMarkerManager\*\*.

\* \*\*Méthode B — En tant qu'application externe (Windows) :\*\*

&#x20; Double-cliquez simplement sur `ColorMarkerManager.py` depuis n'importe quel dossier (Bureau, Documents...) pendant que DaVinci Resolve est ouvert.



\*(Note pour macOS / Linux en lancement externe : le script est configuré par défaut avec le chemin API de Windows. Pour le lancer hors de Resolve sur Mac/Linux, ajoutez les chemins API DaVinci Resolve à votre variable d'environnement `PYTHONPATH`).\*



\---



\## Fonctionnalités principales



\### 1. Suivi des retours clients (« Fait / À faire »)

\* \*\*Validation en un clic :\*\* Cliquez sur la case `☐` d'une ligne pour la passer à `☑`.

\* \*\*Changement de couleur automatique :\*\* Le marqueur bascule immédiatement dans la couleur choisie dans le menu \*\*Couleur Fait\*\* (par défaut \*\*Cream\*\*, modifiable à tout moment) et la ligne se grise dans le tableau.

\* \*\*Restauration intelligente :\*\* La couleur d'origine du marqueur est sauvegardée dans ses métadonnées internes (`customData`). Si vous décochez la case, le marqueur retrouve sa couleur initiale.

\* \*\*Nettoyage rapide :\*\* Le bouton \*\*🧹 Purger faits\*\* supprime en un clic tous les marqueurs validés une fois la version exportée.



\### 2. Import rapide depuis le presse-papiers

\* Copiez un message client (e-mail, Slack, WhatsApp...) contenant une liste de timecodes (`Ctrl+C`), puis cliquez sur \*\*📋 Coller retours\*\*.

\* \*\*Formats reconnus :\*\* `HH:MM:SS:FF`, `HH:MM:SS` ou `MM:SS` (avec séparateurs `:` ou `;`).

\* \*\*Décalage automatique :\*\* Si le client note à partir de `00:00:00` alors que votre timeline démarre à `01:00:00:00`, le script recale automatiquement les marqueurs sur la timeline.



\### 3. Navigation et création rapide

\* \*\*Synchronisation bidirectionnelle :\*\* Cliquer sur un marqueur dans le tableau déplace instantanément la tête de lecture de DaVinci Resolve au timecode correspondant.

\* \*\*Auto-sync :\*\* Met à jour automatiquement la liste toutes les 2 secondes si vous ajoutez ou modifiez des marqueurs directement dans Resolve.

\* \*\*Ajout au curseur :\*\* Créez un marqueur de la couleur sélectionnée directement sur la timeline (\*\*+ Timeline\*\*) ou sur le plan vidéo sous la tête de lecture (\*\*+ Clip actif\*\*).

\* \*\*Capture d'image :\*\* Le bouton \*\*📷 Still\*\* capture une image de référence dans la galerie d'étalonnage (page Color).



\### 4. Recherche et filtres avancés

\* \*\*Filtre multi-couleurs (`Couleurs ▼`) :\*\* Affichez ou masquez chaque couleur indépendamment, avec compteur en temps réel et raccourcis \*Tout afficher\* / \*Tout masquer\*.

\* \*\*Filtres combinables :\*\* Filtrez par \*\*Source\*\* (\*Tous\*, \*Timeline\*, \*Clips\*), par \*\*État\*\* (\*Tous\*, \*À faire\*, \*Faits\*) ou par mot-clé / timecode.



\### 5. Édition, suppression et Import / Export CSV

\* \*\*Édition directe :\*\* Double-cliquez sur la couleur, le nom ou la note d'une ligne pour la modifier directement dans le tableau, ou utilisez le panneau du bas.

\* \*\*Suppression multiple :\*\* Sélectionnez une ou plusieurs lignes (`Ctrl` ou `Maj`), puis appuyez sur \*\*Suppr\*\*, faites un \*\*clic droit\*\* ou cliquez sur \*\*Suppr.\*\*.

\* \*\*Mode Compact (`◱ Compact`) :\*\* Réduit la fenêtre en une fine barre d'outils flottante au-dessus de Resolve.

\* \*\*CSV :\*\* Exportez et réimportez vos listes de marqueurs (incluant leur statut \*Fait / À faire\*).



\---



\## Raccourcis clavier



| Raccourci | Action |

| :--- | :--- |

| \*\*`Ctrl + F`\*\* | Placer le curseur dans la barre de recherche |

| \*\*`Alt + ↑` / `Alt + ↓`\*\* | Naviguer vers le marqueur précédent / suivant |

| \*\*`Suppr`\*\* | Supprimer le(s) marqueur(s) sélectionné(s) |

| \*\*`Double-clic`\*\* | Éditer directement une cellule (Couleur, Nom, Note) |

| \*\*`Clic droit`\*\* | Ouvrir le menu contextuel (Basculer Fait / Supprimer) |

| \*\*`Entrée`\*\* | Valider la modification dans le champ Note |



\---



\## Dépannage \& Sauvegarde



\* \*\*Message « Impossible de se connecter à DaVinci Resolve » :\*\*

&#x20; 1. Vérifiez qu'un projet et une timeline sont bien ouverts dans Resolve.

&#x20; 2. Assurez-vous que l'option \*External scripting using\* est réglée sur \*\*Local\*\* (et non \*None\*).

&#x20; 3. Si vous utilisez la version gratuite de DaVinci Resolve (non Studio), lancez impérativement le script depuis le menu \*\*Workspace > Scripts > Utility\*\* à l'intérieur du logiciel.

\* \*\*Sauvegarde des préférences :\*\*

&#x20; Vos réglages (position et taille de fenêtre, couleurs masquées, couleur « Fait », épinglage) sont enregistrés automatiquement dans le fichier `\~/.resolve\_marker\_manager.json` à la fermeture de la fenêtre.



