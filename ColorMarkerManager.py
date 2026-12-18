import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
import json
import os
import re
import sys

try:
    import DaVinciResolveScript as dvr
except ImportError:
    if sys.platform == "darwin":
        sys.path.append("/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting/Modules")
    elif sys.platform.startswith("linux"):
        sys.path.append("/opt/resolve/Developer/Scripting/Modules")
    else:
        sys.path.append(r"C:\ProgramData\Blackmagic Design\DaVinci Resolve\Support\Developer\Scripting\Modules")
    import DaVinciResolveScript as dvr

MARKER_COLORS = {
    "Blue": "#007FE3", "Cyan": "#00CED1", "Green": "#1FB558", "Yellow": "#E5B800",
    "Red": "#E03C31", "Pink": "#FF69B4", "Purple": "#9B59B6", "Fuchsia": "#D938A6",
    "Rose": "#F06292", "Lavender": "#9575CD", "Sky": "#4FC3F7", "Mint": "#4DB6AC",
    "Lemon": "#DCE775", "Sand": "#D7CCC8", "Cocoa": "#8D6E63", "Cream": "#FFF9C4"
}
COLORS = list(MARKER_COLORS.keys())

BG_MAIN = "#212126"
BG_PANEL = "#28282E"
BG_INPUT = "#18181C"
BG_ROW_ALT = "#1E1E24"
BG_HOVER = "#34343C"
BG_SELECT = "#3B3326"
FG_TEXT = "#D8D8DE"
FG_MUTED = "#8A8A93"
FG_DONE = "#666670"
ACCENT_GOLD = "#E5A93C"
ACCENT_GOLD_HOVER = "#F2B94E"
ACCENT_GOLD_PRESSED = "#C48D29"
BORDER_COLOR = "#141417"

CONFIG_PATH = os.path.join(os.path.expanduser("~"), ".resolve_marker_manager.json")

# --- Fonts: same look on Windows / macOS / Linux ---
# Tk point sizes render ~25% smaller on macOS (72 dpi) than on Windows (96 dpi),
# so sizes are scaled up on macOS.
if sys.platform == "darwin":
    FONT_UI, FONT_MONO, FONT_SCALE = "Helvetica Neue", "Menlo", 4 / 3
elif sys.platform.startswith("linux"):
    FONT_UI, FONT_MONO, FONT_SCALE = "DejaVu Sans", "DejaVu Sans Mono", 1.0
else:
    FONT_UI, FONT_MONO, FONT_SCALE = "Segoe UI", "Consolas", 1.0

def ui_font(size, weight=None):
    size = round(size * FONT_SCALE)
    return (FONT_UI, size, weight) if weight else (FONT_UI, size)

def mono_font(size, weight=None):
    size = round(size * FONT_SCALE)
    return (FONT_MONO, size, weight) if weight else (FONT_MONO, size)

class RoundedButton(tk.Canvas):
    def __init__(self, parent, text, command=None, bg_color=BG_PANEL, fg_color=FG_TEXT,
                 hover_color=BG_HOVER, active_color=BG_INPUT, radius=10, width=None, height=28, font=ui_font(9)):
        parent_bg = parent.cget("background") if isinstance(parent, (tk.Tk, tk.Frame, tk.Canvas)) else BG_PANEL
        if width is None:
            width = max(36, len(text) * 8 + 20)
        super().__init__(parent, width=width, height=height, bg=parent_bg, highlightthickness=0, bd=0, cursor="hand2")
        self.command = command
        self.bg_color = bg_color
        self.fg_color = fg_color
        self.hover_color = hover_color
        self.active_color = active_color
        self.radius = radius
        self.text = text
        self.font = font
        self.current_bg = bg_color

        self.bind("<Configure>", lambda e: self.draw())
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
        self.bind("<ButtonPress-1>", self.on_press)
        self.bind("<ButtonRelease-1>", self.on_release)

    def draw(self):
        self.delete("all")
        w, h, r = self.winfo_width(), self.winfo_height(), self.radius
        if w <= 1 or h <= 1:
            return
        r = min(r, w // 2, h // 2)
        points = [
            r, 0, w - r, 0, w, 0, w, r, w, h - r, w, h, w - r, h,
            r, h, 0, h, 0, h - r, 0, r, 0, 0
        ]
        self.create_polygon(points, smooth=True, fill=self.current_bg, outline="")
        self.create_text(w / 2, h / 2, text=self.text, fill=self.fg_color, font=self.font)

    def set_text(self, new_text):
        self.text = new_text
        self.draw()

    def on_enter(self, e):
        self.current_bg = self.hover_color
        self.draw()

    def on_leave(self, e):
        self.current_bg = self.bg_color
        self.draw()

    def on_press(self, e):
        self.current_bg = self.active_color
        self.draw()

    def on_release(self, e):
        self.current_bg = self.hover_color
        self.draw()
        if self.command:
            self.command()
class MarkerManagerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Color Marker Manager — Resolve Studio")
        self.root.configure(bg=BG_MAIN)
        self.root.attributes("-topmost", True)

        self.config = self.load_config()
        self.root.geometry(self.config.get("geometry", "1060x640+100+100"))
        self.compact_mode = False
        self.saved_full_geometry = self.config.get("geometry", "1060x640+100+100")

        self.apply_hybrid_theme()

        self.resolve = dvr.scriptapp("Resolve")
        if not self.resolve:
            messagebox.showerror(
                "Error",
                "Unable to connect to DaVinci Resolve.\nCheck 'External scripting using: Local' in Preferences."
            )
            sys.exit(1)

        self.markers_data = []
        self.filtered_markers = []
        self.selected_marker = None
        self.last_state_signature = None
        self.is_inline_editing = False

        saved_hidden = set(self.config.get("hidden_colors", []))
        self.color_vars = {c: tk.BooleanVar(value=(c not in saved_hidden)) for c in COLORS}

        self.setup_ui()
        self.refresh_markers(force=True)

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.root.bind("<Alt-Up>", lambda e: self.navigate_marker(-1))
        self.root.bind("<Alt-Down>", lambda e: self.navigate_marker(1))
        self.root.bind("<Control-f>", self.focus_search)
        self.root.bind("<Control-F>", self.focus_search)
        self.schedule_auto_refresh()

    def focus_search(self, event=None):
        if self.compact_mode:
            self.toggle_compact_mode()
        self.search_entry.focus_set()
        self.search_entry.select_range(0, tk.END)
        return "break"

    def load_config(self):
        if os.path.exists(CONFIG_PATH):
            try:
                with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return {}

    def save_config(self):
        if not self.compact_mode:
            self.config["geometry"] = self.root.geometry()
        self.config["topmost"] = self.topmost_var.get()
        self.config["autorefresh"] = self.autorefresh_var.get()
        self.config["done_color"] = self.done_color_var.get()
        self.config["hidden_colors"] = [c for c, var in self.color_vars.items() if not var.get()]
        try:
            with open(CONFIG_PATH, "w", encoding="utf-8") as f:
                json.dump(self.config, f)
        except Exception:
            pass

    def on_close(self):
        self.save_config()
        self.root.destroy()

    def apply_hybrid_theme(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(".", background=BG_MAIN, foreground=FG_TEXT, fieldbackground=BG_INPUT,
                        bordercolor=BORDER_COLOR, darkcolor=BORDER_COLOR, lightcolor=BG_PANEL,
                        troughcolor=BG_INPUT, font=ui_font(9))
        style.configure("TFrame", background=BG_MAIN)
        style.configure("Panel.TFrame", background=BG_PANEL)
        style.configure("TLabel", background=BG_MAIN, foreground=FG_TEXT)
        style.configure("Panel.TLabel", background=BG_PANEL, foreground=FG_TEXT)
        style.configure("Status.TLabel", background=BG_MAIN, foreground=FG_MUTED, font=ui_font(8))

        style.configure("TLabelframe", background=BG_PANEL, bordercolor=BORDER_COLOR, relief="solid")
        style.configure("TLabelframe.Label", background=BG_PANEL, foreground=ACCENT_GOLD, font=ui_font(8, "bold"))

        style.configure("TButton", background=BG_PANEL, foreground=FG_TEXT, bordercolor=BORDER_COLOR, padding=(9, 4), relief="flat")
        style.map("TButton", background=[("active", BG_HOVER), ("pressed", BG_INPUT)])

        style.configure("Gold.TButton", background=ACCENT_GOLD, foreground="#141417", font=ui_font(9, "bold"), padding=(10, 4))
        style.map("Gold.TButton", background=[("active", ACCENT_GOLD_HOVER), ("pressed", ACCENT_GOLD_PRESSED)])

        style.configure("TCheckbutton", background=BG_MAIN, foreground=FG_TEXT, indicatorbackground=BG_INPUT, indicatorforeground=ACCENT_GOLD)
        style.map("TCheckbutton", background=[("active", BG_MAIN)])

        style.configure("TEntry", fieldbackground=BG_INPUT, foreground=FG_TEXT, insertcolor=ACCENT_GOLD, padding=4)
        style.configure("TCombobox", fieldbackground=BG_INPUT, background=BG_PANEL, foreground=FG_TEXT, arrowcolor=ACCENT_GOLD, padding=3)
        style.map("TCombobox", fieldbackground=[("readonly", BG_INPUT)], selectbackground=[("readonly", BG_INPUT)], selectforeground=[("readonly", FG_TEXT)])

        self.root.option_add("*TCombobox*Listbox.background", BG_INPUT)
        self.root.option_add("*TCombobox*Listbox.foreground", FG_TEXT)
        self.root.option_add("*TCombobox*Listbox.selectBackground", ACCENT_GOLD)
        self.root.option_add("*TCombobox*Listbox.selectForeground", "#141417")

        style.configure("Treeview", background=BG_INPUT, foreground=FG_TEXT, fieldbackground=BG_INPUT, bordercolor=BORDER_COLOR, rowheight=26)
        style.configure("Treeview.Heading", background=BG_PANEL, foreground=FG_MUTED, bordercolor=BORDER_COLOR, font=ui_font(8, "bold"), relief="flat")
        style.map("Treeview.Heading", background=[("active", BG_HOVER)])
        style.map("Treeview", background=[("selected", BG_SELECT)], foreground=[("selected", "#FFFFFF")])
        style.configure("Vertical.TScrollbar", background=BG_PANEL, troughcolor=BG_INPUT, bordercolor=BORDER_COLOR, arrowcolor=FG_MUTED)
    def setup_ui(self):
        gold_opts = dict(bg_color=ACCENT_GOLD, fg_color="#141417", hover_color=ACCENT_GOLD_HOVER,
                         active_color=ACCENT_GOLD_PRESSED, font=ui_font(9, "bold"), radius=12)
        std_opts = dict(bg_color=BG_PANEL, fg_color=FG_TEXT, hover_color=BG_HOVER,
                        active_color=BG_INPUT, font=ui_font(9), radius=12)

        # Barre 1 : Navigation, Création rapide, Couleur "Fait", Mode compact
        bar1 = tk.Frame(self.root, bg=BG_MAIN)
        bar1.pack(fill="x", padx=10, pady=(10, 5))

        RoundedButton(bar1, text="◀ Prev.", width=74, command=lambda: self.navigate_marker(-1), **gold_opts).pack(side="left", padx=(0, 5))
        RoundedButton(bar1, text="Next ▶", width=74, command=lambda: self.navigate_marker(1), **gold_opts).pack(side="left", padx=(0, 10))

        ttk.Label(bar1, text="Create:").pack(side="left", padx=(2, 4))
        self.new_color = ttk.Combobox(bar1, values=COLORS, state="readonly", width=10)
        self.new_color.set("Red")
        self.new_color.pack(side="left", padx=(0, 6))

        RoundedButton(bar1, text="+ Timeline", width=88, command=lambda: self.add_marker_at_playhead("timeline"), **gold_opts).pack(side="left", padx=(0, 5))
        RoundedButton(bar1, text="+ Active clip", width=92, command=lambda: self.add_marker_at_playhead("clip"), **gold_opts).pack(side="left", padx=(0, 6))
        RoundedButton(bar1, text="📋 Paste feedback", width=116, command=self.paste_raw_feedback, **gold_opts).pack(side="left", padx=(0, 12))

        ttk.Label(bar1, text="Done color:").pack(side="left")
        self.done_color_var = tk.StringVar(value=self.config.get("done_color", "Cream"))
        self.done_color_cb = ttk.Combobox(bar1, textvariable=self.done_color_var, values=COLORS, state="readonly", width=9)
        self.done_color_cb.pack(side="left", padx=(4, 10))

        self.compact_btn = RoundedButton(bar1, text="◱ Compact", width=90, command=self.toggle_compact_mode, **std_opts)
        self.compact_btn.pack(side="right")

        self.topmost_var = tk.BooleanVar(value=self.config.get("topmost", True))
        self.root.attributes("-topmost", self.topmost_var.get())
        ttk.Checkbutton(bar1, text="Pin", variable=self.topmost_var,
                        command=lambda: self.root.attributes("-topmost", self.topmost_var.get())).pack(side="right", padx=(0, 8))

        self.autorefresh_var = tk.BooleanVar(value=self.config.get("autorefresh", True))
        ttk.Checkbutton(bar1, text="Auto-sync", variable=self.autorefresh_var).pack(side="right", padx=(0, 8))

        # Barre 2 : Recherche, Filtres avancés, Purge, Import/Export
        self.bar2 = tk.Frame(self.root, bg=BG_MAIN)
        self.bar2.pack(fill="x", padx=10, pady=(3, 8))

        RoundedButton(self.bar2, text="↻", width=34, command=lambda: self.refresh_markers(force=True), **std_opts).pack(side="left", padx=(0, 8))

        ttk.Label(self.bar2, text="Search:").pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *args: self.populate_tree())
        self.search_entry = ttk.Entry(self.bar2, textvariable=self.search_var, width=18)
        self.search_entry.pack(side="left", padx=(4, 10))

        ttk.Label(self.bar2, text="Source:").pack(side="left")
        self.source_filter = ttk.Combobox(self.bar2, values=["All", "Timeline", "Clips"], state="readonly", width=9)
        self.source_filter.set("All")
        self.source_filter.pack(side="left", padx=(4, 10))
        self.source_filter.bind("<<ComboboxSelected>>", lambda e: self.populate_tree())

        ttk.Label(self.bar2, text="Status:").pack(side="left")
        self.state_filter = ttk.Combobox(self.bar2, values=["All", "To do", "Done"], state="readonly", width=8)
        self.state_filter.set("All")
        self.state_filter.pack(side="left", padx=(4, 10))
        self.state_filter.bind("<<ComboboxSelected>>", lambda e: self.populate_tree())

        self.color_filter_btn = RoundedButton(
            self.bar2, text=self.get_color_filter_label(), width=132,
            command=self.open_color_filter_menu, **std_opts
        )
        self.color_filter_btn.pack(side="left", padx=(0, 10))

        self.color_menu = tk.Menu(self.root, tearoff=0, bg=BG_PANEL, fg=FG_TEXT,
                                  activebackground=BG_HOVER, activeforeground=ACCENT_GOLD, bd=1)
        self.color_menu.add_command(label="✓ Show all", command=lambda: self.set_all_colors(True))
        self.color_menu.add_command(label="✕ Hide all", command=lambda: self.set_all_colors(False))
        self.color_menu.add_separator()
        for cname in COLORS:
            self.color_menu.add_checkbutton(
                label=f"  {cname} (0)",
                variable=self.color_vars[cname],
                selectcolor=ACCENT_GOLD,
                command=self.on_color_filter_changed
            )

        RoundedButton(self.bar2, text="Export CSV", width=84, command=self.export_csv, **std_opts).pack(side="right", padx=(5, 0))
        RoundedButton(self.bar2, text="Import CSV", width=84, command=self.import_csv, **std_opts).pack(side="right", padx=(5, 0))
        RoundedButton(self.bar2, text="🧹 Purge done", width=102, command=self.purge_done_markers, **std_opts).pack(side="right")

        # Tableau principal
        self.tree_frame = ttk.Frame(self.root, padding=(10, 0, 10, 0))
        self.tree_frame.pack(fill="both", expand=True)

        columns = ("done", "type", "tc", "color", "name", "note")
        self.tree = ttk.Treeview(self.tree_frame, columns=columns, show="headings", selectmode="extended")
        self.tree.heading("done", text="DONE")
        self.tree.heading("type", text="TYPE")
        self.tree.heading("tc", text="TIMECODE")
        self.tree.heading("color", text="COLOR")
        self.tree.heading("name", text="NAME / CLIP")
        self.tree.heading("note", text="NOTE")

        self.tree.column("done", width=48, anchor="center", stretch=False)
        self.tree.column("type", width=85, anchor="center")
        self.tree.column("tc", width=95, anchor="center")
        self.tree.column("color", width=100, anchor="w")
        self.tree.column("name", width=190)
        self.tree.column("note", width=360)

        for cname, hex_val in MARKER_COLORS.items():
            self.tree.tag_configure(f"{cname}_even", foreground=hex_val, background=BG_INPUT)
            self.tree.tag_configure(f"{cname}_odd", foreground=hex_val, background=BG_ROW_ALT)

        self.tree.tag_configure("done_even", foreground=FG_DONE, background=BG_INPUT)
        self.tree.tag_configure("done_odd", foreground=FG_DONE, background=BG_ROW_ALT)

        scrollbar = ttk.Scrollbar(self.tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        self.tree.bind("<Button-1>", self.on_tree_single_click)
        self.tree.bind("<Double-1>", self.on_tree_double_click)
        self.tree.bind("<Delete>", lambda e: self.delete_selected_markers())
        self.tree.bind("<Button-3>", self.on_tree_right_click)

        # Menu contextuel clic droit
        self.context_menu = tk.Menu(self.root, tearoff=0, bg=BG_PANEL, fg=FG_TEXT,
                                    activebackground=BG_HOVER, activeforeground=ACCENT_GOLD)
        self.context_menu.add_command(label="☑ Toggle Done / To do", command=self.toggle_selected_done)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="🗑 Delete selection (Del)", command=self.delete_selected_markers)

        # Zone d'édition en bas
        self.edit_frame = ttk.LabelFrame(self.root, text=" SELECTED MARKER ", padding=10)
        self.edit_frame.pack(fill="x", padx=10, pady=(8, 4))

        row1 = tk.Frame(self.edit_frame, bg=BG_PANEL)
        row1.pack(fill="x", pady=(0, 6))

        self.compact_tc_lbl = ttk.Label(row1, text="--:--:--:--", style="Panel.TLabel", font=mono_font(10, "bold"), foreground=ACCENT_GOLD)
        self.compact_tc_lbl.pack(side="left", padx=(0, 12))

        ttk.Label(row1, text="Name:", style="Panel.TLabel").pack(side="left")
        self.edit_name = ttk.Entry(row1, width=26)
        self.edit_name.pack(side="left", padx=(4, 12))

        ttk.Label(row1, text="Color:", style="Panel.TLabel").pack(side="left")
        self.edit_color = ttk.Combobox(row1, values=COLORS, state="readonly", width=10)
        self.edit_color.pack(side="left", padx=(4, 10))

        panel_btn_opts = dict(bg_color=BG_INPUT, fg_color=FG_TEXT, hover_color=BG_HOVER, active_color=BG_MAIN, font=ui_font(9), radius=12)
        RoundedButton(row1, text="Apply", width=88, command=self.save_marker_changes, **gold_opts).pack(side="right", padx=(6, 0))
        RoundedButton(row1, text="📷 Still", width=76, command=self.grab_still, **panel_btn_opts).pack(side="right", padx=(6, 0))
        RoundedButton(row1, text="Delete", width=72, command=self.delete_selected_markers, **panel_btn_opts).pack(side="right")

        row2 = tk.Frame(self.edit_frame, bg=BG_PANEL)
        row2.pack(fill="x")
        ttk.Label(row2, text="Note:", style="Panel.TLabel").pack(side="left")
        self.edit_note = ttk.Entry(row2)
        self.edit_note.pack(side="left", fill="x", expand=True, padx=(6, 0))
        self.edit_note.bind("<Return>", lambda e: self.save_marker_changes())

        # Barre de statut tout en bas
        self.status_bar = ttk.Frame(self.root, padding=(10, 0, 10, 6))
        self.status_bar.pack(fill="x")
        self.status_lbl = ttk.Label(self.status_bar, text="0 markers shown", style="Status.TLabel")
        self.status_lbl.pack(side="left")
        ttk.Label(
            self.status_bar,
            text="Click ☐/☑: Done  •  Ctrl+F: Search  •  Del: Delete  •  Alt+↑/↓: Navigate",
            style="Status.TLabel"
        ).pack(side="right")
    # --- Gestion du filtre multi-couleurs & compteurs ---
    def get_color_filter_label(self):
        active_count = sum(1 for v in self.color_vars.values() if v.get())
        total = len(COLORS)
        return f"Colors ({active_count}/{total}) ▼"

    def update_color_menu_counts(self):
        counts = {c: 0 for c in COLORS}
        for m in self.markers_data:
            col = m.get("color")
            if col in counts:
                counts[col] += 1
        # Les 3 premiers éléments du menu sont : Tout afficher, Tout masquer, Séparateur
        for idx, cname in enumerate(COLORS):
            self.color_menu.entryconfig(idx + 3, label=f"  {cname} ({counts[cname]})")

    def open_color_filter_menu(self):
        x = self.color_filter_btn.winfo_rootx()
        y = self.color_filter_btn.winfo_rooty() + self.color_filter_btn.winfo_height()
        self.color_menu.tk_popup(x, y)

    def set_all_colors(self, state):
        for var in self.color_vars.values():
            var.set(state)
        self.on_color_filter_changed()

    def on_color_filter_changed(self):
        self.color_filter_btn.set_text(self.get_color_filter_label())
        self.populate_tree()

    # --- Métadonnées d'état "Fait" dans customData ---
    def parse_done_metadata(self, custom_data_str, current_color):
        if custom_data_str:
            try:
                data = json.loads(custom_data_str)
                if isinstance(data, dict) and "__rmm_done" in data:
                    return bool(data["__rmm_done"]), data.get("orig_color", current_color), data.get("user_data", "")
            except Exception:
                pass
        return False, current_color, custom_data_str or ""

    def build_done_metadata(self, is_done, orig_color, user_data):
        if not is_done:
            return user_data
        payload = {"__rmm_done": True, "orig_color": orig_color}
        if user_data:
            payload["user_data"] = user_data
        return json.dumps(payload, ensure_ascii=False)

    def toggle_marker_done(self, m, force_state=None):
        is_done, orig_color, user_data = self.parse_done_metadata(m["customData"], m["color"])
        new_done = (not is_done) if force_state is None else force_state
        if new_done == is_done:
            return

        done_color = self.done_color_var.get() or "Cream"
        if new_done:
            saved_orig = m["color"]
            new_color = done_color
            new_custom = self.build_done_metadata(True, saved_orig, user_data)
        else:
            new_color = orig_color if orig_color in COLORS else "Red"
            new_custom = self.build_done_metadata(False, new_color, user_data)

        target = m["target"]
        offset = m["offset"]
        target.DeleteMarkerAtFrame(offset)
        target.AddMarker(offset, new_color, m.get("raw_name", m["name"]), m["note"], m["duration"], new_custom)

    def toggle_selected_done(self):
        sel = self.tree.selection()
        if not sel:
            return
        for row_id in sel:
            idx = int(row_id)
            if idx < len(self.filtered_markers):
                self.toggle_marker_done(self.filtered_markers[idx])
        self.refresh_markers(force=True)

    # --- Navigation & UI ---
    def toggle_compact_mode(self):
        if not self.compact_mode:
            self.saved_full_geometry = self.root.geometry()
            self.bar2.pack_forget()
            self.tree_frame.pack_forget()
            self.status_bar.pack_forget()
            self.compact_btn.set_text("❐ Expand")
            self.root.geometry("920x150")
            self.compact_mode = True
        else:
            self.bar2.pack(fill="x", padx=10, pady=(3, 8), after=self.root.winfo_children()[0])
            self.tree_frame.pack(fill="both", expand=True, before=self.edit_frame)
            self.status_bar.pack(fill="x", after=self.edit_frame)
            self.compact_btn.set_text("◱ Compact")
            self.root.geometry(self.saved_full_geometry)
            self.compact_mode = False

    def frames_to_tc(self, frame_num, fps):
        f = int(round(fps))
        h = frame_num // (3600 * f)
        m = (frame_num % (3600 * f)) // (60 * f)
        s = (frame_num % (60 * f)) // f
        fr = frame_num % f
        return f"{h:02d}:{m:02d}:{s:02d}:{fr:02d}"

    def tc_to_frames(self, tc_str, fps):
        try:
            parts = [int(p) for p in tc_str.replace(";", ":").split(":")]
            if len(parts) != 4:
                return None
            f = int(round(fps))
            return ((parts[0] * 3600 + parts[1] * 60 + parts[2]) * f) + parts[3]
        except Exception:
            return None

    def schedule_auto_refresh(self):
        if self.autorefresh_var.get() and not self.is_inline_editing:
            focused = self.root.focus_get()
            if focused not in (self.edit_name, self.edit_note, self.search_entry):
                self.refresh_markers(force=False)
        self.root.after(2000, self.schedule_auto_refresh)
    def refresh_markers(self, force=True):
        pm = self.resolve.GetProjectManager()
        project = pm.GetCurrentProject()
        if not project:
            return
        timeline = project.GetCurrentTimeline()
        if not timeline:
            return

        self.timeline = timeline
        start_frame = timeline.GetStartFrame()
        fps = float(timeline.GetSetting("timelineFrameRate"))

        new_data = []
        tl_markers = timeline.GetMarkers() or {}
        for offset, info in tl_markers.items():
            abs_frame = start_frame + offset
            col = info.get("color", "Blue")
            cdata = info.get("customData", "")
            is_done, orig_col, _ = self.parse_done_metadata(cdata, col)
            new_data.append({
                "type": "Timeline", "target": timeline, "offset": offset, "abs_frame": abs_frame,
                "tc": self.frames_to_tc(abs_frame, fps), "color": col,
                "name": info.get("name", ""), "raw_name": info.get("name", ""),
                "note": info.get("note", ""), "duration": info.get("duration", 1),
                "customData": cdata, "done": is_done, "orig_color": orig_col
            })

        video_tracks = timeline.GetTrackCount("video")
        for track_idx in range(1, video_tracks + 1):
            items = timeline.GetItemListInTrack("video", track_idx) or []
            for item in items:
                clip_markers = item.GetMarkers() or {}
                if not clip_markers:
                    continue
                clip_start = item.GetStart()
                clip_end = item.GetEnd()
                left_offset = item.GetLeftOffset()
                clip_name = item.GetName()
                for m_frame, info in clip_markers.items():
                    abs_frame = clip_start + (m_frame - left_offset)
                    if clip_start <= abs_frame <= clip_end:
                        col = info.get("color", "Blue")
                        cdata = info.get("customData", "")
                        is_done, orig_col, _ = self.parse_done_metadata(cdata, col)
                        new_data.append({
                            "type": f"Clip (V{track_idx})", "target": item, "offset": m_frame, "abs_frame": abs_frame,
                            "tc": self.frames_to_tc(abs_frame, fps), "color": col,
                            "name": f"{info.get('name', '')} [{clip_name}]".strip(), "raw_name": info.get("name", ""),
                            "note": info.get("note", ""), "duration": info.get("duration", 1),
                            "customData": cdata, "done": is_done, "orig_color": orig_col
                        })

        new_data.sort(key=lambda x: x["abs_frame"])
        signature = [(m["type"], m["abs_frame"], m["color"], m["name"], m["note"], m["done"]) for m in new_data]

        if not force and signature == self.last_state_signature:
            return

        self.last_state_signature = signature
        self.markers_data = new_data
        self.update_color_menu_counts()
        self.populate_tree()

    def populate_tree(self):
        prev_sel = self.tree.selection()

        for row in self.tree.get_children():
            self.tree.delete(row)

        src_f = self.source_filter.get()
        state_f = self.state_filter.get()
        query = self.search_var.get().strip().lower()
        self.filtered_markers = []

        done_count = 0
        for m in self.markers_data:
            if m["done"]:
                done_count += 1
            if src_f == "Timeline" and m["type"] != "Timeline":
                continue
            if src_f == "Clips" and not m["type"].startswith("Clip"):
                continue
            if state_f == "To do" and m["done"]:
                continue
            if state_f == "Done" and not m["done"]:
                continue
            if not self.color_vars.get(m["color"], tk.BooleanVar(value=True)).get():
                continue
            if query and (query not in m["name"].lower() and query not in m["note"].lower() and query not in m["tc"].lower()):
                continue

            idx = len(self.filtered_markers)
            self.filtered_markers.append(m)
            parity = "even" if idx % 2 == 0 else "odd"
            row_tag = f"done_{parity}" if m["done"] else f"{m['color']}_{parity}"
            done_icon = "☑" if m["done"] else "☐"
            color_label = f" ■ {m['color']}"
            self.tree.insert("", "end", iid=str(idx), tags=(row_tag,), values=(
                done_icon, m["type"], m["tc"], color_label, m["name"], m["note"]
            ))

        self.status_lbl.configure(
            text=f"{len(self.filtered_markers)} shown of {len(self.markers_data)}  •  {done_count} done"
        )

        valid_prev = [pid for pid in prev_sel if self.tree.exists(pid)]
        if valid_prev:
            self.tree.selection_set(valid_prev)

    def on_select(self, event):
        sel = self.tree.selection()
        if not sel:
            return
        idx = int(sel[0])
        if idx >= len(self.filtered_markers):
            return
        m = self.filtered_markers[idx]
        self.selected_marker = m
        self.compact_tc_lbl.configure(text=m["tc"])
        self.timeline.SetCurrentTimecode(m["tc"])

        self.edit_name.delete(0, tk.END)
        self.edit_name.insert(0, m.get("raw_name", m["name"]))
        self.edit_color.set(m["color"])
        self.edit_note.delete(0, tk.END)
        self.edit_note.insert(0, m["note"])

    def on_tree_single_click(self, event):
        region = self.tree.identify("region", event.x, event.y)
        if region != "cell":
            return
        col_id = self.tree.identify_column(event.x)
        if col_id != "#1":
            return

        row_id = self.tree.identify_row(event.y)
        if not row_id:
            return
        idx = int(row_id)
        if idx >= len(self.filtered_markers):
            return

        self.toggle_marker_done(self.filtered_markers[idx])
        self.refresh_markers(force=True)
        if self.tree.exists(row_id):
            self.tree.selection_set(row_id)
        return "break"

    def on_tree_right_click(self, event):
        row_id = self.tree.identify_row(event.y)
        if row_id and row_id not in self.tree.selection():
            self.tree.selection_set(row_id)
        if self.tree.selection():
            self.context_menu.tk_popup(event.x_root, event.y_root)
    def on_tree_double_click(self, event):
        region = self.tree.identify("region", event.x, event.y)
        if region != "cell":
            return

        row_id = self.tree.identify_row(event.y)
        col_id = self.tree.identify_column(event.x)
        if not row_id or col_id not in ("#4", "#5", "#6"):
            return

        idx = int(row_id)
        if idx >= len(self.filtered_markers):
            return
        m = self.filtered_markers[idx]

        bbox = self.tree.bbox(row_id, col_id)
        if not bbox:
            return
        x, y, w, h = bbox
        self.is_inline_editing = True

        if col_id == "#4":
            combo = ttk.Combobox(self.tree, values=COLORS, state="readonly")
            combo.set(m["color"])
            combo.place(x=x, y=y, width=w, height=h)
            combo.focus_set()
            combo.event_generate("<Button-1>")

            def cleanup_combo(e=None):
                self.is_inline_editing = False
                if combo.winfo_exists():
                    combo.destroy()

            def apply_color(e=None):
                new_col = combo.get()
                cleanup_combo()
                if new_col and new_col != m["color"]:
                    self.update_marker_direct(m, new_col, m.get("raw_name", m["name"]), m["note"])

            combo.bind("<<ComboboxSelected>>", apply_color)
            combo.bind("<FocusOut>", cleanup_combo)
            combo.bind("<Escape>", cleanup_combo)
            return

        field = "name" if col_id == "#5" else "note"
        initial_val = m.get("raw_name", m["name"]) if field == "name" else m["note"]

        entry = ttk.Entry(self.tree)
        entry.insert(0, initial_val)
        entry.select_range(0, tk.END)
        entry.place(x=x, y=y, width=w, height=h)
        entry.focus_set()

        def cleanup_entry(e=None):
            self.is_inline_editing = False
            if entry.winfo_exists():
                entry.destroy()

        def commit(e=None):
            val = entry.get()
            cleanup_entry()
            new_name = val if field == "name" else m.get("raw_name", m["name"])
            new_note = val if field == "note" else m["note"]
            self.update_marker_direct(m, m["color"], new_name, new_note)

        entry.bind("<Return>", commit)
        entry.bind("<Escape>", cleanup_entry)
        entry.bind("<FocusOut>", cleanup_entry)

    def update_marker_direct(self, m, new_color, new_name, new_note):
        target = m["target"]
        offset = m["offset"]
        target.DeleteMarkerAtFrame(offset)
        target.AddMarker(offset, new_color, new_name, new_note, m["duration"], m["customData"])
        self.refresh_markers(force=True)

    def navigate_marker(self, direction):
        if not self.filtered_markers:
            return
        sel = self.tree.selection()
        if not sel:
            next_idx = 0 if direction >= 0 else len(self.filtered_markers) - 1
        else:
            curr = int(sel[0])
            next_idx = (curr + direction) % len(self.filtered_markers)
        self.tree.selection_set(str(next_idx))
        self.tree.see(str(next_idx))

    def add_marker_at_playhead(self, mode):
        if not hasattr(self, "timeline"):
            return
        fps = float(self.timeline.GetSetting("timelineFrameRate"))
        curr_tc = self.timeline.GetCurrentTimecode()
        abs_frame = self.tc_to_frames(curr_tc, fps)
        if abs_frame is None:
            return
        color = self.new_color.get()

        if mode == "timeline":
            offset = abs_frame - self.timeline.GetStartFrame()
            self.timeline.AddMarker(offset, color, "Color Note", "", 1, "")
        else:
            item = self.timeline.GetCurrentVideoItem()
            if not item:
                messagebox.showwarning("No clip", "No active video clip detected under the playhead.")
                return
            m_frame = item.GetLeftOffset() + (abs_frame - item.GetStart())
            item.AddMarker(m_frame, color, "Shot Note", "", 1, "")

        self.refresh_markers(force=True)

    def paste_raw_feedback(self):
        if not hasattr(self, "timeline"):
            return
        try:
            raw_text = self.root.clipboard_get()
        except tk.TclError:
            messagebox.showwarning("Clipboard empty", "Copy the client feedback first (Ctrl+C).")
            return

        fps = float(self.timeline.GetSetting("timelineFrameRate"))
        f_rate = int(round(fps))
        start_frame = self.timeline.GetStartFrame()
        end_frame = self.timeline.GetEndFrame()
        color = self.new_color.get()

        # Détecte HH:MM:SS:FF, HH:MM:SS ou MM:SS (avec séparateurs : ou ;)
        tc_pattern = re.compile(r"\b(\d{1,2})[:;](\d{2})(?:[:;](\d{2}))?(?:[:;](\d{2}))?\b")
        added = 0

        for line in raw_text.splitlines():
            clean_line = line.strip()
            if not clean_line:
                continue
            match = tc_pattern.search(clean_line)
            if not match:
                continue

            g1, g2, g3, g4 = match.groups()
            if g3 is not None and g4 is not None:
                h, m, s, fr = int(g1), int(g2), int(g3), int(g4)
            elif g3 is not None:
                h, m, s, fr = int(g1), int(g2), int(g3), 0
            else:
                h, m, s, fr = 0, int(g1), int(g2), 0

            parsed_frame = ((h * 3600 + m * 60 + s) * f_rate) + fr

            # Si le client note à partir de 00:00:00 alors que la timeline commence à 01:00:00:00
            if parsed_frame < start_frame and (start_frame + parsed_frame) <= end_frame:
                offset = parsed_frame
            else:
                offset = parsed_frame - start_frame

            if offset < 0:
                offset = parsed_frame

            note_text = (clean_line[:match.start()] + clean_line[match.end():]).strip(" -–—:|\t•*[]()")
            if not note_text:
                note_text = "Retour client"

            self.timeline.AddMarker(offset, color, "Client Feedback", note_text, 1, "")
            added += 1

        if added == 0:
            messagebox.showinfo(
                "No timecode found",
                "No valid timecode (HH:MM:SS:FF, HH:MM:SS or MM:SS) was found in the clipboard."
            )
            return

        self.refresh_markers(force=True)
        messagebox.showinfo("Import successful", f"{added} client feedback item(s) added to the timeline.")

    def purge_done_markers(self):
        done_markers = [m for m in self.markers_data if m["done"]]
        if not done_markers:
            messagebox.showinfo("Purge", "No marker checked 'Done' to delete.")
            return

        if not messagebox.askyesno(
            "Purge done markers",
            f"Permanently delete the {len(done_markers)} marker(s) checked 'Done'?"
        ):
            return

        for m in done_markers:
            m["target"].DeleteMarkerAtFrame(m["offset"])

        self.selected_marker = None
        self.compact_tc_lbl.configure(text="--:--:--:--")
        self.edit_name.delete(0, tk.END)
        self.edit_note.delete(0, tk.END)
        self.refresh_markers(force=True)

    def save_marker_changes(self):
        if not self.selected_marker:
            return
        self.update_marker_direct(self.selected_marker, self.edit_color.get(), self.edit_name.get(), self.edit_note.get())

    def delete_selected_markers(self):
        sel = self.tree.selection()
        targets = []
        if sel:
            for row_id in sel:
                idx = int(row_id)
                if idx < len(self.filtered_markers):
                    targets.append(self.filtered_markers[idx])
        elif self.selected_marker:
            targets.append(self.selected_marker)

        if not targets:
            return

        if len(targets) > 1:
            if not messagebox.askyesno("Confirmation", f"Permanently delete these {len(targets)} markers?"):
                return

        for m in targets:
            m["target"].DeleteMarkerAtFrame(m["offset"])

        self.selected_marker = None
        self.compact_tc_lbl.configure(text="--:--:--:--")
        self.edit_name.delete(0, tk.END)
        self.edit_note.delete(0, tk.END)
        self.refresh_markers(force=True)

    def grab_still(self):
        if hasattr(self, "timeline"):
            self.timeline.GrabStill()

    def export_csv(self):
        if not self.filtered_markers:
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV file", "*.csv")], title="Export markers")
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f, delimiter=";")
            writer.writerow(["Done", "Type", "Timecode", "Color", "Name", "Note"])
            for m in self.filtered_markers:
                writer.writerow(["Yes" if m["done"] else "No", m["type"], m["tc"], m["color"], m["name"], m["note"]])
        messagebox.showinfo("Export successful", f"{len(self.filtered_markers)} markers exported.")

    def import_csv(self):
        path = filedialog.askopenfilename(filetypes=[("CSV file", "*.csv")], title="Import markers (Timecode;Color;Name;Note)")
        if not path or not hasattr(self, "timeline"):
            return
        fps = float(self.timeline.GetSetting("timelineFrameRate"))
        start_frame = self.timeline.GetStartFrame()
        count = 0
        with open(path, "r", encoding="utf-8-sig") as f:
            sample = f.read(1024)
            f.seek(0)
            delim = ";" if ";" in sample else ","
            reader = csv.DictReader(f, delimiter=delim)
            for row in reader:
                tc = row.get("Timecode") or row.get("timecode") or ""
                abs_frame = self.tc_to_frames(tc.strip(), fps)
                if abs_frame is None:
                    continue
                col = (row.get("Couleur") or row.get("Color") or "Blue").strip()
                if col not in COLORS:
                    col = "Blue"
                name = (row.get("Nom") or row.get("Name") or "").strip()
                note = (row.get("Note") or row.get("Notes") or "").strip()
                done_raw = (row.get("Fait") or row.get("Done") or "").strip().lower()
                is_done = done_raw in ("oui", "yes", "1", "true", "x", "☑")

                cdata = ""
                if is_done:
                    done_col = self.done_color_var.get() or "Cream"
                    cdata = self.build_done_metadata(True, col, "")
                    col = done_col

                self.timeline.AddMarker(abs_frame - start_frame, col, name, note, 1, cdata)
                count += 1
        self.refresh_markers(force=True)
        messagebox.showinfo("Import complete", f"{count} markers added to the timeline.")

if __name__ == "__main__":
    root = tk.Tk()
    app = MarkerManagerApp(root)
    root.mainloop()
