&#x20;\<div align="center">

# Color Marker Manager

**Advanced floating marker manager for DaVinci Resolve**
Designed to streamline editing, color grading, and timecoded client feedback management.

**Gestionnaire de marqueurs avancé à interface flottante pour DaVinci Resolve**
Conçu pour accélérer le montage, l'étalonnage et le suivi des retours clients timecodés.



\


[English](#english) • [Français](#français)

\<br>



\</div>

---

# English

## Installation

### 1. Requirements

| Software                   | Details                                                                                             |
| :------------------------- | :-------------------------------------------------------------------------------------------------- |
| **DaVinci Resolve Studio** | Recommended for external scripting                                                                  |
| **DaVinci Resolve** (Free) | Can only be launched from *Workspace > Scripts*                                                     |
| **Python 3.x**             | Versions 3.6 to 3.12 recommended, with `tkinter` enabled (included by default on Windows and macOS) |

### 2. Enable scripting in DaVinci Resolve

1. Open **DaVinci Resolve**.
2. Go to **DaVinci Resolve > Preferences > System > General**.
3. Set **External scripting using** to **Local**.
4. Click **Save**, then restart DaVinci Resolve.

### 3. Install the script

Copy `ColorMarkerManager.py` into the appropriate folder for your operating system. It will then appear under **Workspace > Scripts > Utility**.

\<details>
\<summary>\<b>Windows\</b>\</summary>
\<br>

All users (recommended):

```text
C:\ProgramData\Blackmagic Design\DaVinci Resolve\Fusion\Scripts\Utility\
```

Current user only:

```text
%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Scripts\Utility\
```

\</details>

\<details> \<summary>\<b>macOS\</b>\</summary> \<br>

All users (recommended):

```text
/Library/Application Support/Blackmagic Design/DaVinci Resolve/Fusion/Scripts/Utility/
```

Current user only:

```text
~/Library/Application Support/Blackmagic Design/DaVinci Resolve/Fusion/Scripts/Utility/
```

\</details>

\<details> \<summary>\<b>Linux\</b>\</summary> \<br>

All users (recommended):

```text
/opt/resolve/Fusion/Scripts/Utility/
```

Depending on your distribution, the path may be `/home/resolve/Fusion/Scripts/Utility/`.

Current user only:

```text
~/.local/share/DaVinciResolve/Fusion/Scripts/Utility/
```

\</details>

> [!NOTE]
> If the `Utility` subfolder does not exist, create it manually.

### 4. Launch the tool

**Method A: From DaVinci Resolve (recommended)**\<br>
Open your project, then go to **Workspace > Scripts > Utility > ColorMarkerManager**.

**Method B: As a standalone application (Windows)**\<br>
With DaVinci Resolve running, double-click `ColorMarkerManager.py` from any folder (Desktop, Documents, etc.).

> [!IMPORTANT]
> On macOS and Linux, the script is configured by default to use the Windows API path. To run it outside Resolve, add the DaVinci Resolve API paths to the `PYTHONPATH` environment variable.

---

## Features

### ✅ Client feedback tracking (Done / To Do)

- **One-click completion:** Click the `☐` checkbox to mark an item as `☑`.
- **Automatic color change:** The marker switches to the color selected in the **Done Color** menu (**Cream** by default), and the corresponding row is grayed out.
- **Smart restoration:** The original marker color is saved in its metadata (`customData`) and restored when the checkbox is unchecked.
- **Quick cleanup:** **🧹 Purge Done** removes all completed markers once the current version has been exported.

### 📋 Import feedback from clipboard

Copy a client message (email, Slack, WhatsApp, etc.) containing timecodes, then click **📋 Paste Feedback**.

- **Supported formats:** `HH:MM:SS:FF`, `HH:MM:SS` or `MM:SS`, using either `:` or `;` separators.
- **Automatic offset adjustment:** Notes starting at `00:00:00` are automatically shifted to match a timeline starting at `01:00:00:00`.

### 🎯 Navigation and quick marker creation

| Feature                     | Description                                                           |
| :-------------------------- | :-------------------------------------------------------------------- |
| **Two-way synchronization** | Clicking a marker in the list moves the playhead to its timecode      |
| **Auto-sync**               | The list refreshes every 2 seconds to reflect changes made in Resolve |
| **+ Timeline**              | Creates a marker in the selected color on the timeline                |
| **+ Active Clip**           | Creates a marker on the video clip underneath the playhead            |
| **📷 Still**                | Captures a reference still in the gallery (Color page)                |

### 🔍 Search and filters

- **Colors ▼:** Show or hide individual marker colors, with live counters and *Show All* / *Hide All* shortcuts.
- **Combined filters:**
  - **Source:** *All*, *Timeline*, *Clips*
  - **Status:** *All*, *To Do*, *Done*
  - **Search:** Keyword or timecode

### ✏️ Editing, deletion and CSV

- **Direct editing:** Double-click a color, name, or note, or use the bottom editing panel.
- **Multiple deletion:** Select markers using \<kbd>Ctrl\</kbd> or \<kbd>Shift\</kbd>, then press \<kbd>Delete\</kbd>, right-click, or use the **Delete** button.
- **Compact Mode (`◱ Compact`):** Shrinks the window into a slim floating toolbar that stays above Resolve.
- **CSV:** Export and re-import marker lists, including Done / To Do status.

---

## Keyboard shortcuts

| Shortcut                                           | Action                              |
| :------------------------------------------------- | :---------------------------------- |
| \<kbd>Ctrl\</kbd> + \<kbd>F\</kbd>                 | Focus the search bar                |
| \<kbd>Alt\</kbd> + \<kbd>↑\</kbd> / \<kbd>↓\</kbd> | Previous / Next marker              |
| \<kbd>Delete\</kbd>                                | Delete selected marker(s)           |
| \<kbd>Double-click\</kbd>                          | Edit a cell (Color, Name, Note)     |
| \<kbd>Right-click\</kbd>                           | Context menu (Toggle Done / Delete) |
| \<kbd>Enter\</kbd>                                 | Confirm changes in the Note field   |

---

## Troubleshooting

### "Unable to connect to DaVinci Resolve"

1. Make sure both a **project** and a **timeline** are open.
2. Check that **External scripting using** is set to **Local** (not *None*).
3. With the Free version (non-Studio), you must launch the script from **Workspace > Scripts > Utility**.

## Saving preferences

When the window closes, the following settings are saved in `~/.resolve_marker_manager.json`:

- Window position and size
- Hidden marker colors
- Done color
- Always-on-top setting

---

# Français

## Installation

### 1. Prérequis

| Logiciel                      | Détails                                                                                          |
| :---------------------------- | :----------------------------------------------------------------------------------------------- |
| **DaVinci Resolve Studio**    | Recommandé pour le scripting externe                                                             |
| **DaVinci Resolve** (gratuit) | Lancement uniquement depuis le menu *Workspace > Scripts*                                        |
| **Python 3.x**                | Versions 3.6 à 3.12 recommandées, avec `tkinter` activé (inclus par défaut sur Windows et macOS) |

### 2. Activer le scripting dans DaVinci Resolve

1. Ouvrez **DaVinci Resolve**.
2. Allez dans **DaVinci Resolve > Préférences > Système > Général**.
3. Réglez **External scripting using** sur **Local**.
4. Cliquez sur **Enregistrer**, puis redémarrez DaVinci Resolve.

### 3. Copier le script

Copiez `ColorMarkerManager.py` dans le dossier correspondant à votre système. Il apparaîtra dans **Workspace > Scripts > Utility**.

\<details>
\<summary>\<b>Windows\</b>\</summary>
\<br>

Tous les utilisateurs (recommandé) :

```text
C:\ProgramData\Blackmagic Design\DaVinci Resolve\Fusion\Scripts\Utility\
```

Utilisateur actuel uniquement :

```text
%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Scripts\Utility\
```

\</details>

\<details> \<summary>\<b>macOS\</b>\</summary> \<br>

Tous les utilisateurs (recommandé) :

```text
/Library/Application Support/Blackmagic Design/DaVinci Resolve/Fusion/Scripts/Utility/
```

Utilisateur actuel uniquement :

```text
~/Library/Application Support/Blackmagic Design/DaVinci Resolve/Fusion/Scripts/Utility/
```

\</details>

\<details> \<summary>\<b>Linux\</b>\</summary> \<br>

Tous les utilisateurs (recommandé) :

```text
/opt/resolve/Fusion/Scripts/Utility/
```

Selon votre distribution, le chemin peut être `/home/resolve/Fusion/Scripts/Utility/`.

Utilisateur actuel uniquement :

```text
~/.local/share/DaVinciResolve/Fusion/Scripts/Utility/
```

\</details>

> [!NOTE]
> Si le sous-dossier `Utility` n'existe pas, créez-le manuellement.

### 4. Lancer l'outil

**Méthode A : depuis DaVinci Resolve (recommandé)**\<br>
Ouvrez votre projet, puis allez dans **Workspace > Scripts > Utility > ColorMarkerManager**.

**Méthode B : en application externe (Windows)**\<br>
DaVinci Resolve étant ouvert, double-cliquez sur `ColorMarkerManager.py` depuis n'importe quel dossier (Bureau, Documents…).

> [!IMPORTANT]
> Sur macOS et Linux, le script est configuré par défaut avec le chemin API de Windows. Pour le lancer hors de Resolve, ajoutez les chemins API DaVinci Resolve à la variable d'environnement `PYTHONPATH`.

---

## Fonctionnalités

### ✅ Suivi des retours clients (« Fait / À faire »)

- **Validation en un clic :** la case `☐` d'une ligne passe à `☑`.
- **Changement de couleur automatique :** le marqueur prend la couleur choisie dans le menu **Couleur Fait** (**Cream** par défaut) et la ligne se grise.
- **Restauration intelligente :** la couleur d'origine est sauvegardée dans les métadonnées du marqueur (`customData`) et revient si vous décochez la case.
- **Nettoyage rapide :** **🧹 Purger faits** supprime tous les marqueurs validés une fois la version exportée.

### 📋 Import depuis le presse-papiers

Copiez un message client (e-mail, Slack, WhatsApp…) contenant des timecodes, puis cliquez sur **📋 Coller retours**.

- **Formats reconnus :** `HH:MM:SS:FF`, `HH:MM:SS` ou `MM:SS`, avec séparateurs `:` ou `;`.
- **Décalage automatique :** des notes partant de `00:00:00` sont recalées sur une timeline démarrant à `01:00:00:00`.

### 🎯 Navigation et création rapide

| Fonction                             | Description                                                                           |
| :----------------------------------- | :------------------------------------------------------------------------------------ |
| **Synchronisation bidirectionnelle** | Un clic sur un marqueur du tableau déplace la tête de lecture à son timecode          |
| **Auto-sync**                        | La liste se met à jour toutes les 2 secondes selon les changements faits dans Resolve |
| **+ Timeline**                       | Crée un marqueur de la couleur sélectionnée sur la timeline                           |
| **+ Clip actif**                     | Crée un marqueur sur le plan vidéo sous la tête de lecture                            |
| **📷 Still**                         | Capture une image de référence dans la galerie (page Color)                           |

### 🔍 Recherche et filtres

- **Couleurs ▼ :** affichez ou masquez chaque couleur, avec compteur en temps réel et raccourcis *Tout afficher* / *Tout masquer*.
- **Filtres combinables :**
  - **Source :** *Tous*, *Timeline*, *Clips*
  - **État :** *Tous*, *À faire*, *Faits*
  - **Recherche :** mot-clé ou timecode

### ✏️ Édition, suppression et CSV

- **Édition directe :** double-cliquez sur la couleur, le nom ou la note, ou utilisez le panneau du bas.
- **Suppression multiple :** sélectionnez avec \<kbd>Ctrl\</kbd> ou \<kbd>Maj\</kbd>, puis \<kbd>Suppr\</kbd>, clic droit ou bouton **Suppr.**
- **Mode Compact (`◱ Compact`) :** réduit la fenêtre en une fine barre d'outils flottante au-dessus de Resolve.
- **CSV :** export et réimport des listes de marqueurs, statut *Fait / À faire* inclus.

---

## Raccourcis clavier

| Raccourci                                          | Action                                       |
| :------------------------------------------------- | :------------------------------------------- |
| \<kbd>Ctrl\</kbd> + \<kbd>F\</kbd>                 | Placer le curseur dans la barre de recherche |
| \<kbd>Alt\</kbd> + \<kbd>↑\</kbd> / \<kbd>↓\</kbd> | Marqueur précédent / suivant                 |
| \<kbd>Suppr\</kbd>                                 | Supprimer le(s) marqueur(s) sélectionné(s)   |
| \<kbd>Double-clic\</kbd>                           | Éditer une cellule (Couleur, Nom, Note)      |
| \<kbd>Clic droit\</kbd>                            | Menu contextuel (Basculer Fait / Supprimer)  |
| \<kbd>Entrée\</kbd>                                | Valider la modification du champ Note        |

---

## Dépannage

### « Impossible de se connecter à DaVinci Resolve »

1. Vérifiez qu'un **projet** et une **timeline** sont ouverts.
2. Vérifiez que **External scripting using** est réglé sur **Local** (et non *None*).
3. Avec la version gratuite (non Studio), lancez impérativement le script depuis **Workspace > Scripts > Utility**.

## Sauvegarde des préférences

À la fermeture de la fenêtre, ces réglages sont enregistrés dans `~/.resolve_marker_manager.json` :

- Position et taille de la fenêtre
- Couleurs masquées
- Couleur « Fait »
- Épinglage de la fenêtre

---

\<div align="center">

**Color Marker Manager** — An open-source tool for DaVinci Resolve.

\</div>
