<div align="center">
 
# Color Marker Manager
 
**Advanced floating-window marker manager for DaVinci Resolve**<br>
Built to speed up editing, color grading and the tracking of timecoded client feedback.
 
![Python](https://img.shields.io/badge/Python-3.6%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![DaVinci Resolve](https://img.shields.io/badge/DaVinci%20Resolve-18%21%7C%2019%20%7C%2020-E5A93C?style=for-the-badge)
![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-28282E?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-1FB558?style=for-the-badge)

🇬🇧 **English** • [🇫🇷 Français](README.fr.md)
 
[Installation](#installation) •
[Features](#features) •
[Shortcuts](#keyboard-shortcuts) •
[Troubleshooting](#troubleshooting) •
[Preferences](#saving-preferences) •
[Thanks](#thanks)
 
<br>
 
![Interface preview](assets/preview.png)
 
</div>
 
---
 
## Installation
 
### 1. Requirements
 
| Software | Details |
| :--- | :--- |
| **DaVinci Resolve Studio** | Recommended for external scripting |
| **DaVinci Resolve** (free) | Can only be launched from the *Workspace > Scripts* menu |
| **Python 3.x** | Versions 3.6 to 3.12 recommended, with `tkinter` enabled (included by default on Windows and macOS) |
 
### 2. Enable scripting in DaVinci Resolve
 
1. Open **DaVinci Resolve**.
2. Go to **DaVinci Resolve > Preferences > System > General**.
3. Set **External scripting using** to **Local**.
4. Click **Save**, then restart DaVinci Resolve.
 
### 3. Copy the script
 
Copy `ColorMarkerManager.py` into the folder matching your system. It will appear under **Workspace > Scripts > Utility**.
 
<details>
<summary><b>Windows</b></summary>
<br>
 
All users (recommended):
 
```text
C:\ProgramData\Blackmagic Design\DaVinci Resolve\Fusion\Scripts\Utility\
```
 
Current user only:
 
```text
%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Scripts\Utility\
```
 
</details>
 
<details>
<summary><b>macOS</b></summary>
<br>
 
All users (recommended):
 
```text
/Library/Application Support/Blackmagic Design/DaVinci Resolve/Fusion/Scripts/Utility/
```
 
Current user only:
 
```text
~/Library/Application Support/Blackmagic Design/DaVinci Resolve/Fusion/Scripts/Utility/
```
 
</details>
 
<details>
<summary><b>Linux</b></summary>
<br>
 
All users (recommended):
 
```text
/opt/resolve/Fusion/Scripts/Utility/
```
 
Depending on your distribution, the path may be `/home/resolve/Fusion/Scripts/Utility/`.
 
Current user only:
 
```text
~/.local/share/DaVinciResolve/Fusion/Scripts/Utility/
```
 
</details>
 
> [!NOTE]
> If the `Utility` subfolder does not exist, create it manually.
 
### 4. Launch the tool
 
**Method A: from DaVinci Resolve (recommended)**<br>
Open your project, then **Workspace > Scripts > Utility > ColorMarkerManager**.
 
**Method B: as an external application (Windows)**<br>
With DaVinci Resolve open, double-click `ColorMarkerManager.py` from any folder (Desktop, Documents…).
 
> [!IMPORTANT]
> The script finds the DaVinci Resolve API path automatically on Windows, macOS and Linux. To launch it outside Resolve on macOS, also define the `RESOLVE_SCRIPT_LIB` environment variable:
>
> ```bash
> export RESOLVE_SCRIPT_LIB="/Applications/DaVinci Resolve/DaVinci Resolve.app/Contents/Libraries/Fusion/fusionscript.so"
> ```
 
---
 
## Features

### 🖥️ Interface at a glance

| Area | Content |
| :--- | :--- |
| **Top bar** | `◀` `▶` previous / next marker • **Add:** color + **+ Timeline** / **+ Clip** • **📋 Paste** • **⋯** menu |
| **Search row** | Search field, **Source**, **Status** and **Colors ▼** filters |
| **Marker table** | `DONE` • `TYPE` • `TIMECODE` • `DURATION` • `COLOR` • `NAME / CLIP` • `NOTE` |
| **Selected marker** | Timecode, name, color, **Delete**, **📷 Still** (with a **▼** menu), **Apply**, note |
| **Bottom bar** | Marker counter • **Pin** • **A-** / **A+** (text size) • **◱ Compact** |

The window can be narrowed down to about 750 px at the default text size, which keeps it usable on a small screen. Only the **Name** and **Note** columns shrink.

The **⋯** menu holds the occasional actions: **Done color**, **Import CSV...**, **Export CSV...**, **🧹 Purge done...** and **Help**.

### ✅ Client feedback tracking ("Done / To do")

- **One-click validation:** a row's `☐` box turns into `☑`.
- **Automatic color change:** the marker takes the color chosen in the **Done color** menu (**Cream** by default) and the row is greyed out.
- **Smart restore:** the original color is saved in the marker's metadata (`customData`) and comes back if you uncheck the box.
- **Quick cleanup:** **🧹 Purge done** deletes all validated markers once the version has been exported.

### 📋 Import from the clipboard

Copy a client message (e-mail, Slack, WhatsApp…) containing timecodes, then click **📋 Paste**.

- **Recognized formats:** `HH:MM:SS:FF`, `HH:MM:SS` or `MM:SS`, with `:` or `;` separators.
- **Automatic offset:** notes starting at `00:00:00` are shifted to fit a timeline starting at `01:00:00:00`.

### 🎯 Navigation and quick creation

| Feature | Description |
| :--- | :--- |
| **Two-way sync** | Clicking a marker in the table moves the playhead to its timecode |
| **Auto-sync** | Always on: the list refreshes every 2 seconds according to changes made in Resolve (paused while you edit a field) |
| **+ Timeline** | Creates a marker of the selected color on the timeline |
| **+ Clip** | Creates a marker on the video clip under the playhead |
| **📷 Still** | Captures a reference frame into the gallery (Color page) |

### 📊 Sorting and duration

- **Click any column header** to sort: first click ascending (▲), second click descending (▼), third click back to timeline order.
- **DURATION** is shown in an adaptive format, with only the non-zero units: `2s`, `1s 12f`, `2m 31s 15f`. A one-frame marker (the default) shows `—`.
- The selection follows the marker when the order changes, and <kbd>Alt</kbd> + <kbd>↑</kbd> / <kbd>↓</kbd> follows the order shown on screen.

### 📷 Stills

Click **📷 Still** to grab a still into the gallery, labelled with the timecode and the marker name. Click the **▼** next to it (or right-click **📷 Still**) to grab and export a still as **PNG**, **JPG**, **TIFF** or **DPX**.

- **File names without `:`:** the timecode uses dashes, for example `00-00-18-05_Marker name`, because most operating systems do not accept `:` in a file name.
- **Same name from the gallery:** in Resolve, right-click the gray background of the Gallery and check **Use labels on still export**. A still exported from the gallery then gets the same name as one exported by the tool. Stills grabbed with an older version keep their old labels.

### 🔍 Search and filters

- **Colors ▼:** show or hide each color, with a live counter and *Show all* / *Hide all* shortcuts.
- **Combinable filters:**
  - **Source:** *All*, *Timeline*, *Clips*
  - **Status:** *All*, *To do*, *Done*
  - **Search:** keyword or timecode

### ✏️ Editing, deletion and CSV

- **Direct editing:** double-click the color, name or note, or use the bottom panel.
- **Multiple deletion:** select with <kbd>Ctrl</kbd> or <kbd>Shift</kbd>, then <kbd>Del</kbd>, right-click or the **Delete** button.
- **Compact mode (`◱ Compact`):** shrinks the window into a slim floating toolbar above Resolve. The bottom bar stays visible, so you can always switch back.
- **CSV:** export and re-import marker lists from the **⋯** menu, *Done / To do* status included.

---

## Keyboard shortcuts

| Shortcut | Action |
| :--- | :--- |
| <kbd>Ctrl</kbd> + <kbd>F</kbd> | Put the cursor in the search bar |
| <kbd>Alt</kbd> + <kbd>↑</kbd> / <kbd>↓</kbd> | Previous / next marker |
| <kbd>Del</kbd> | Delete the selected marker(s) |
| <kbd>Double-click</kbd> | Edit a cell (Color, Name, Note) |
| <kbd>Right-click</kbd> | Context menu (Toggle Done / Delete) |
| <kbd>Enter</kbd> | Confirm the edit of the Note field |

---

## Troubleshooting

### "Unable to connect to DaVinci Resolve"

1. Check that a project **and** a timeline are open.
2. Check that **External scripting using** is set to **Local** (not *None*).
3. With the free version (non-Studio), you must launch the script from **Workspace > Scripts > Utility**.

### The list does not update

The list refreshes every 2 seconds, but not while the cursor is in the name or note fields of the bottom panel: click elsewhere. If it still does not update, any error is written to `~/.resolve_marker_manager_error.log`. Please include this file when reporting the problem.

## Saving preferences

When the window is closed, these settings are saved to `~/.resolve_marker_manager.json`:

- window position and size;
- hidden colors;
- "Done" color;
- pinning;
- text size.

---

## Thanks

A big thank you to **Xabier Elkorobarrutia** for all his tests of the tools and all his feedback.
