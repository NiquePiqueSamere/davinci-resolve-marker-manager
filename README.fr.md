<div align="center">
 
# Color Marker Manager
 
**Gestionnaire de marqueurs avancé à interface flottante pour DaVinci Resolve**<br>
Conçu pour accélérer le montage, l'étalonnage et le suivi des retours clients timecodés.
 
![Python](https://img.shields.io/badge/Python-3.6%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![DaVinci Resolve](https://img.shields.io/badge/DaVinci%20Resolve-18%21%7C%2019%20%7C%2020-E5A93C?style=for-the-badge)
![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-28282E?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-1FB558?style=for-the-badge)

[🇬🇧 English](README.md) • 🇫🇷 **Français**
 
[Installation](#installation) •
[Fonctionnalités](#fonctionnalités) •
[Raccourcis](#raccourcis-clavier) •
[Dépannage](#dépannage) •
[Préférences](#sauvegarde-des-préférences)
 
<br>
 
![Aperçu de l'interface](assets/preview.png)
 
</div>
 
---
 
## Installation
 
### 1. Prérequis
 
| Logiciel | Détails |
| :--- | :--- |
| **DaVinci Resolve Studio** | Recommandé pour le scripting externe |
| **DaVinci Resolve** (gratuit) | Lancement uniquement depuis le menu *Workspace > Scripts* |
| **Python 3.x** | Versions 3.6 à 3.12 recommandées, avec `tkinter` activé (inclus par défaut sur Windows et macOS) |
 
### 2. Activer le scripting dans DaVinci Resolve
 
1. Ouvrez **DaVinci Resolve**.
2. Allez dans **DaVinci Resolve > Préférences > Système > Général**.
3. Réglez **External scripting using** sur **Local**.
4. Cliquez sur **Enregistrer**, puis redémarrez DaVinci Resolve.
 
### 3. Copier le script
 
Copiez `ColorMarkerManager.py` dans le dossier correspondant à votre système. Il apparaîtra dans **Workspace > Scripts > Utility**.
 
<details>
<summary><b>Windows</b></summary>
<br>
 
Tous les utilisateurs (recommandé) :
 
```text
C:\ProgramData\Blackmagic Design\DaVinci Resolve\Fusion\Scripts\Utility\
```
 
Utilisateur actuel uniquement :
 
```text
%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Scripts\Utility\
```
 
</details>
 
<details>
<summary><b>macOS</b></summary>
<br>
 
Tous les utilisateurs (recommandé) :
 
```text
/Library/Application Support/Blackmagic Design/DaVinci Resolve/Fusion/Scripts/Utility/
```
 
Utilisateur actuel uniquement :
 
```text
~/Library/Application Support/Blackmagic Design/DaVinci Resolve/Fusion/Scripts/Utility/
```
 
</details>
 
<details>
<summary><b>Linux</b></summary>
<br>
 
Tous les utilisateurs (recommandé) :
 
```text
/opt/resolve/Fusion/Scripts/Utility/
```
 
Selon votre distribution, le chemin peut être `/home/resolve/Fusion/Scripts/Utility/`.
 
Utilisateur actuel uniquement :
 
```text
~/.local/share/DaVinciResolve/Fusion/Scripts/Utility/
```
 
</details>
 
> [!NOTE]
> Si le sous-dossier `Utility` n'existe pas, créez-le manuellement.
 
### 4. Lancer l'outil
 
**Méthode A : depuis DaVinci Resolve (recommandé)**<br>
Ouvrez votre projet, puis **Workspace > Scripts > Utility > ColorMarkerManager**.
 
**Méthode B : en application externe (Windows)**<br>
DaVinci Resolve étant ouvert, double-cliquez sur `ColorMarkerManager.py` depuis n'importe quel dossier (Bureau, Documents…).
 
> [!IMPORTANT]
> Le script trouve automatiquement le chemin de l'API DaVinci Resolve sous Windows, macOS et Linux. Pour le lancer hors de Resolve sur macOS, définissez aussi la variable d'environnement `RESOLVE_SCRIPT_LIB` :
>
> ```bash
> export RESOLVE_SCRIPT_LIB="/Applications/DaVinci Resolve/DaVinci Resolve.app/Contents/Libraries/Fusion/fusionscript.so"
> ```
 
---
 
## Fonctionnalités
 
### ✅ Suivi des retours clients (« Done / To do »)
 
- **Validation en un clic :** la case `☐` d'une ligne passe à `☑`.
- **Changement de couleur automatique :** le marqueur prend la couleur choisie dans le menu **Done color** (**Cream** par défaut) et la ligne se grise.
- **Restauration intelligente :** la couleur d'origine est sauvegardée dans les métadonnées du marqueur (`customData`) et revient si vous décochez la case.
- **Nettoyage rapide :** **🧹 Purge done** supprime tous les marqueurs validés une fois la version exportée.
 
### 📋 Import depuis le presse-papiers
 
Copiez un message client (e-mail, Slack, WhatsApp…) contenant des timecodes, puis cliquez sur **📋 Paste feedback**.
 
- **Formats reconnus :** `HH:MM:SS:FF`, `HH:MM:SS` ou `MM:SS`, avec séparateurs `:` ou `;`.
- **Décalage automatique :** des notes partant de `00:00:00` sont recalées sur une timeline démarrant à `01:00:00:00`.
 
### 🎯 Navigation et création rapide
 
| Fonction | Description |
| :--- | :--- |
| **Synchronisation bidirectionnelle** | Un clic sur un marqueur du tableau déplace la tête de lecture à son timecode |
| **Auto-sync** | La liste se met à jour toutes les 2 secondes selon les changements faits dans Resolve |
| **+ Timeline** | Crée un marqueur de la couleur sélectionnée sur la timeline |
| **+ Active clip** | Crée un marqueur sur le plan vidéo sous la tête de lecture |
| **📷 Still** | Capture une image de référence dans la galerie (page Color) |
 
### 🔍 Recherche et filtres
 
- **Colors ▼:** affichez ou masquez chaque couleur, avec compteur en temps réel et raccourcis *Show all* / *Hide all*.
- **Filtres combinables :**
  - **Source:** *All*, *Timeline*, *Clips*
  - **Status:** *All*, *To do*, *Done*
  - **Search:** mot-clé ou timecode
 
### ✏️ Édition, suppression et CSV
 
- **Édition directe :** double-cliquez sur la couleur, le nom ou la note, ou utilisez le panneau du bas.
- **Suppression multiple :** sélectionnez avec <kbd>Ctrl</kbd> ou <kbd>Maj</kbd>, puis <kbd>Suppr</kbd>, clic droit ou bouton **Delete**
- **Mode Compact (`◱ Compact`) :** réduit la fenêtre en une fine barre d'outils flottante au-dessus de Resolve.
- **CSV :** export et réimport des listes de marqueurs, statut *Done / To do* inclus.
 
---
 
## Raccourcis clavier
 
| Raccourci | Action |
| :--- | :--- |
| <kbd>Ctrl</kbd> + <kbd>F</kbd> | Placer le curseur dans la barre de recherche |
| <kbd>Alt</kbd> + <kbd>↑</kbd> / <kbd>↓</kbd> | Marqueur précédent / suivant |
| <kbd>Suppr</kbd> | Supprimer le(s) marqueur(s) sélectionné(s) |
| <kbd>Double-clic</kbd> | Éditer une cellule (Color, Name, Note) |
| <kbd>Clic droit</kbd> | Menu contextuel (Toggle Done / Delete) |
| <kbd>Entrée</kbd> | Valider la modification du champ Note |
 
---
 
## Dépannage
 
### « Impossible de se connecter à DaVinci Resolve »
 
1. Vérifiez qu'un projet **et** une timeline sont ouverts.
2. Vérifiez que **External scripting using** est réglé sur **Local** (et non *None*).
3. Avec la version gratuite (non Studio), lancez impérativement le script depuis **Workspace > Scripts > Utility**.
 
## Sauvegarde des préférences
 
À la fermeture de la fenêtre, ces réglages sont enregistrés dans `~/.resolve_marker_manager.json` :
 
- position et taille de la fenêtre ;
- couleurs masquées ;
- couleur « Fait » ;
- épinglage.
