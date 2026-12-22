import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
import json
import os
import re
import sys
import time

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

if sys.platform == "darwin":
    FONT_UI, FONT_MONO, BASE_FONT_SCALE = "Helvetica Neue", "Menlo", 4 / 3
elif sys.platform.startswith("linux"):
    FONT_UI, FONT_MONO, BASE_FONT_SCALE = "DejaVu Sans", "DejaVu Sans Mono", 1.0
else:
    FONT_UI, FONT_MONO, BASE_FONT_SCALE = "Segoe UI", "Consolas", 1.0

USER_FONT_MULT = 1.0


def ui_font(size, weight=None):
    scaled = max(7, round(size * BASE_FONT_SCALE * USER_FONT_MULT))
    return (FONT_UI, scaled, weight) if weight else (FONT_UI, scaled)


def mono_font(size, weight=None):
    scaled = max(7, round(size * BASE_FONT_SCALE * USER_FONT_MULT))
    return (FONT_MONO, scaled, weight) if weight else (FONT_MONO, scaled)


class RoundedButton(tk.Canvas):
    def __init__(self, parent, text, command=None, right_command=None, bg_color=BG_PANEL, fg_color=FG_TEXT,
                 hover_color=BG_HOVER, active_color=BG_INPUT, radius=10, width=None, height=28, font_spec=(9, None)):
        parent_bg = parent.cget("background") if isinstance(parent, (tk.Tk, tk.Frame, tk.Canvas)) else BG_PANEL
        self.base_width = width if width is not None else max(36, len(text) * 8 + 20)
        self.base_height = height
        self.font_spec = font_spec
        self.command = command
        self.right_command = right_command
        self.bg_color = bg_color
        self.fg_color = fg_color
        self.hover_color = hover_color
        self.active_color = active_color
        self.radius = radius
        self.text = text
        self.current_bg = bg_color

        super().__init__(
            parent,
            width=round(self.base_width * USER_FONT_MULT),
            height=round(self.base_height * USER_FONT_MULT),
            bg=parent_bg, highlightthickness=0, bd=0, cursor="hand2"
        )

        self.bind("<Configure>", lambda e: self.draw())
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
        self.bind("<ButtonPress-1>", self.on_press)
        self.bind("<ButtonRelease-1>", self.on_release)
        if self.right_command:
            self.bind("<Button-3>", self.on_right_click)
            self.bind("<Button-2>", self.on_right_click)

    def rescale(self):
        new_w = max(28, round(self.base_width * USER_FONT_MULT))
        new_h = max(22, round(self.base_height * USER_FONT_MULT))
        self.configure(width=new_w, height=new_h)
        self.draw()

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
        f_size, f_weight = self.font_spec
        self.create_text(w / 2, h / 2, text=self.text, fill=self.fg_color, font=ui_font(f_size, f_weight))

    def set_text(self, new_text):
        self.text = new_text
        self.base_width = max(36, len(new_text) * 8 + 20)
        self.rescale()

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

    def on_right_click(self, e):
        if self.right_command:
            self.right_command(e)


class MarkerManagerApp:
    def __init__(self, root):
        global USER_FONT_MULT
        self.root = root
        self.root.title("Color Marker Manager — Resolve Studio")
        self.root.configure(bg=BG_MAIN)
        self.root.attributes("-topmost", True)

        self.config = self.load_config()
        try:
            USER_FONT_MULT = round(min(1.35, max(0.85, float(self.config.get("font_mult", 1.0)))), 2)
        except Exception:
            USER_FONT_MULT = 1.0

        self.root.geometry(self.config.get("geometry", "1080x640+100+100"))
        self.compact_mode = False
        self.saved_full_geometry = self.config.get("geometry", "1080x640+100+100")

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
        self.apply_window_constraints()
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
        self.config["done_color"] = self.done_color_var.get()
        self.config["hidden_colors"] = [c for c, var in self.color_vars.items() if not var.get()]
        self.config["font_mult"] = USER_FONT_MULT
        try:
            with open(CONFIG_PATH, "w", encoding="utf-8") as f:
                json.dump(self.config, f)
        except Exception:
            pass

    def on_close(self):
        self.save_config()
        self.root.destroy()

    def apply_window_constraints(self):
        req_w = round(750 * USER_FONT_MULT)
        if self.compact_mode:
            compact_h = max(205, round(215 * USER_FONT_MULT))
            self.root.minsize(req_w, compact_h)
            self.root.geometry(f"{req_w}x{compact_h}")
        else:
            min_h = round(480 * USER_FONT_MULT)
            self.root.minsize(req_w, min_h)
            curr_w = self.root.winfo_width()
            curr_h = self.root.winfo_height()
            if curr_w > 1 and (curr_w < req_w or curr_h < min_h):
                self.root.geometry(f"{max(curr_w, req_w)}x{max(curr_h, min_h)}")

    def change_font_scale(self, delta):
        global USER_FONT_MULT
        new_mult = round(min(1.35, max(0.85, USER_FONT_MULT + delta)), 2)
        if new_mult == USER_FONT_MULT:
            return
        USER_FONT_MULT = new_mult
        self.apply_hybrid_theme()
        self.compact_tc_lbl.configure(font=mono_font(10, "bold"))
        self.update_widget_fonts(self.root)
        self.apply_tree_columns()
        self.apply_window_constraints()
        self.save_config()

    def update_widget_fonts(self, widget):
        for child in widget.winfo_children():
            if isinstance(child, RoundedButton):
                child.rescale()
            elif isinstance(child, tk.Menu):
                child.configure(font=ui_font(9))
            elif isinstance(child, (ttk.Entry, ttk.Combobox)):
                child.configure(font=ui_font(9))
            self.update_widget_fonts(child)

    def apply_hybrid_theme(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(".", background=BG_MAIN, foreground=FG_TEXT, fieldbackground=BG_INPUT,
                        bordercolor=BORDER_COLOR, darkcolor=BORDER_COLOR, lightcolor=BG_PANEL,
                        troughcolor=BG_INPUT, font=ui_font(9))
        style.configure("TFrame", background=BG_MAIN)
        style.configure("Panel.TFrame", background=BG_PANEL)
        style.configure("TLabel", background=BG_MAIN, foreground=FG_TEXT, font=ui_font(9))
        style.configure("Panel.TLabel", background=BG_PANEL, foreground=FG_TEXT, font=ui_font(9))
        style.configure("Status.TLabel", background=BG_MAIN, foreground=FG_MUTED, font=ui_font(8))

        style.configure("TLabelframe", background=BG_PANEL, bordercolor=BORDER_COLOR, relief="solid")
        style.configure("TLabelframe.Label", background=BG_PANEL, foreground=ACCENT_GOLD, font=ui_font(8, "bold"))

        style.configure("TButton", background=BG_PANEL, foreground=FG_TEXT, bordercolor=BORDER_COLOR, padding=(9, 4), relief="flat", font=ui_font(9))
        style.map("TButton", background=[("active", BG_HOVER), ("pressed", BG_INPUT)])

        style.configure("Gold.TButton", background=ACCENT_GOLD, foreground="#141417", font=ui_font(9, "bold"), padding=(10, 4))
        style.map("Gold.TButton", background=[("active", ACCENT_GOLD_HOVER), ("pressed", ACCENT_GOLD_PRESSED)])

        style.configure("TCheckbutton", background=BG_MAIN, foreground=FG_TEXT, indicatorbackground=BG_INPUT, indicatorforeground=ACCENT_GOLD, font=ui_font(9))
        style.map("TCheckbutton", background=[("active", BG_MAIN)])

        style.configure("TEntry", fieldbackground=BG_INPUT, foreground=FG_TEXT, insertcolor=ACCENT_GOLD, padding=4, font=ui_font(9))
        style.configure("TCombobox", fieldbackground=BG_INPUT, background=BG_PANEL, foreground=FG_TEXT, arrowcolor=ACCENT_GOLD, padding=3, font=ui_font(9))
        style.map("TCombobox", fieldbackground=[("readonly", BG_INPUT)], selectbackground=[("readonly", BG_INPUT)], selectforeground=[("readonly", FG_TEXT)])

        self.root.option_add("*TCombobox*Listbox.background", BG_INPUT)
        self.root.option_add("*TCombobox*Listbox.foreground", FG_TEXT)
        self.root.option_add("*TCombobox*Listbox.selectBackground", ACCENT_GOLD)
        self.root.option_add("*TCombobox*Listbox.selectForeground", "#141417")
        self.root.option_add("*TCombobox*Listbox.font", ui_font(9))

        dynamic_row_height = max(24, round(28 * USER_FONT_MULT))
        style.configure("Treeview", background=BG_INPUT, foreground=FG_TEXT, fieldbackground=BG_INPUT,
                        bordercolor=BORDER_COLOR, rowheight=dynamic_row_height, font=ui_font(9))
        style.configure("Treeview.Heading", background=BG_PANEL, foreground=FG_MUTED, bordercolor=BORDER_COLOR,
                        font=ui_font(8, "bold"), relief="flat")
        style.map("Treeview.Heading", background=[("active", BG_HOVER)])
        style.map("Treeview", background=[("selected", BG_SELECT)], foreground=[("selected", "#FFFFFF")])
        style.configure("Vertical.TScrollbar", background=BG_PANEL, troughcolor=BG_INPUT, bordercolor=BORDER_COLOR, arrowcolor=FG_MUTED)

    def setup_ui(self):
        gold_opts = dict(bg_color=ACCENT_GOLD, fg_color="#141417", hover_color=ACCENT_GOLD_HOVER,
                         active_color=ACCENT_GOLD_PRESSED, font_spec=(9, "bold"), radius=12)
        std_opts = dict(bg_color=BG_PANEL, fg_color=FG_TEXT, hover_color=BG_HOVER,
                        active_color=BG_INPUT, font_spec=(9, None), radius=12)

        # Barre 1 : Navigation, Création rapide, Couleur "Fait", Taille Police, Mode compact
        self.bar1 = tk.Frame(self.root, bg=BG_MAIN)
        self.bar1.pack(fill="x", padx=10, pady=(10, 5))

        RoundedButton(self.bar1, text="◀", width=36, command=lambda: self.navigate_marker(-1), **gold_opts).pack(side="left", padx=(0, 4))
        RoundedButton(self.bar1, text="▶", width=36, command=lambda: self.navigate_marker(1), **gold_opts).pack(side="left", padx=(0, 10))

        ttk.Label(self.bar1, text="Add:").pack(side="left", padx=(2, 4))
        self.new_color = ttk.Combobox(self.bar1, values=COLORS, state="readonly", width=9)
        self.new_color.set("Red")
        self.new_color.pack(side="left", padx=(0, 6))

        RoundedButton(self.bar1, text="+ Timeline", width=88, command=lambda: self.add_marker_at_playhead("timeline"), **gold_opts).pack(side="left", padx=(0, 4))
        RoundedButton(self.bar1, text="+ Clip", width=64, command=lambda: self.add_marker_at_playhead("clip"), **gold_opts).pack(side="left", padx=(0, 4))
        RoundedButton(self.bar1, text="📋 Paste", width=80, command=self.paste_raw_feedback, **gold_opts).pack(side="left")

        # "⋯" menu: occasional actions
        self.done_color_var = tk.StringVar(value=self.config.get("done_color", "Cream"))
        menu_opts = dict(tearoff=0, bg=BG_PANEL, fg=FG_TEXT, activebackground=BG_HOVER,
                         activeforeground=ACCENT_GOLD, font=ui_font(9))
        self.more_menu = tk.Menu(self.root, **menu_opts)
        done_menu = tk.Menu(self.more_menu, **menu_opts)
        for cname in COLORS:
            done_menu.add_radiobutton(label=cname, value=cname, variable=self.done_color_var, selectcolor=ACCENT_GOLD)
        self.more_menu.add_cascade(label="Done color", menu=done_menu)
        self.more_menu.add_separator()
        self.more_menu.add_command(label="Import CSV...", command=self.import_csv)
        self.more_menu.add_command(label="Export CSV...", command=self.export_csv)
        self.more_menu.add_separator()
        self.more_menu.add_command(label="🧹 Purge done...", command=self.purge_done_markers)
        self.more_menu.add_separator()
        self.more_menu.add_command(label="Help", command=self.show_help)

        RoundedButton(self.bar1, text="⋯", width=36, command=lambda: self.popup_at_pointer(self.more_menu), **std_opts).pack(side="right")

        # Barre 2 : Recherche et filtres
        self.bar2 = tk.Frame(self.root, bg=BG_MAIN)
        self.bar2.pack(fill="x", padx=10, pady=(3, 8))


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
            self.bar2, text=self.get_color_filter_label(), width=136,
            command=self.open_color_filter_menu, **std_opts
        )
        self.color_filter_btn.pack(side="left", padx=(0, 10))

        self.color_menu = tk.Menu(self.root, tearoff=0, bg=BG_PANEL, fg=FG_TEXT,
                                  activebackground=BG_HOVER, activeforeground=ACCENT_GOLD, bd=1, font=ui_font(9))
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

        # Tableau principal
        self.tree_frame = ttk.Frame(self.root, padding=(10, 0, 10, 0))
        self.tree_frame.pack(fill="both", expand=True)

        columns = ("done", "type", "tc", "duration", "color", "name", "note")
        self.tree = ttk.Treeview(self.tree_frame, columns=columns, show="headings", selectmode="extended")
        self.heading_labels = {"done": "DONE", "type": "TYPE", "tc": "TIMECODE", "duration": "DURATION",
                               "color": "COLOR", "name": "NAME / CLIP", "note": "NOTE"}
        self.sort_col = None
        self.sort_desc = False
        for col_key, label in self.heading_labels.items():
            self.tree.heading(col_key, text=label, command=lambda c=col_key: self.on_heading_click(c))

        self.apply_tree_columns()

        for cname, hex_val in MARKER_COLORS.items():
            self.tree.tag_configure(f"{cname}_even", foreground=hex_val, background=BG_INPUT)
            self.tree.tag_configure(f"{cname}_odd", foreground=hex_val, background=BG_ROW_ALT)

        self.tree.tag_configure("done_even", foreground=FG_DONE, background=BG_INPUT)
        self.tree.tag_configure("done_odd", foreground=FG_DONE, background=BG_ROW_ALT)

        scrollbar = ttk.Scrollbar(self.tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)

        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        self.tree.bind("<Button-1>", self.on_tree_single_click)
        self.tree.bind("<Double-1>", self.on_tree_double_click)
        self.tree.bind("<Delete>", lambda e: self.delete_selected_markers())
        self.tree.bind("<Button-3>", self.on_tree_right_click)

        # Menu contextuel clic droit tableau
        self.context_menu = tk.Menu(self.root, tearoff=0, bg=BG_PANEL, fg=FG_TEXT,
                                    activebackground=BG_HOVER, activeforeground=ACCENT_GOLD, font=ui_font(9))
        self.context_menu.add_command(label="☑ Toggle Done / To do", command=self.toggle_selected_done)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="🗑 Delete selection (Del)", command=self.delete_selected_markers)

        # Menu contextuel clic droit bouton Still
        self.still_menu = tk.Menu(self.root, tearoff=0, bg=BG_PANEL, fg=FG_TEXT,
                                  activebackground=BG_HOVER, activeforeground=ACCENT_GOLD, font=ui_font(9))
        self.still_menu.add_command(label="📷 Grab Still to Gallery (TC + Name)", command=self.grab_still)
        self.still_menu.add_separator()
        self.still_menu.add_command(label="💾 Grab & Export Still as PNG...", command=lambda: self.grab_and_export_still("png"))
        self.still_menu.add_command(label="💾 Grab & Export Still as JPG...", command=lambda: self.grab_and_export_still("jpg"))
        self.still_menu.add_command(label="💾 Grab & Export Still as TIFF...", command=lambda: self.grab_and_export_still("tif"))
        self.still_menu.add_command(label="💾 Grab & Export Still as DPX...", command=lambda: self.grab_and_export_still("dpx"))

        # Zone d'édition en bas
        self.edit_frame = ttk.LabelFrame(self.root, text=" SELECTED MARKER ", padding=10)
        self.edit_frame.pack(fill="x", padx=10, pady=(8, 4))

        row1 = tk.Frame(self.edit_frame, bg=BG_PANEL)
        row1.pack(fill="x", pady=(0, 6))

        self.compact_tc_lbl = ttk.Label(row1, text="--:--:--:--", style="Panel.TLabel", font=mono_font(10, "bold"), foreground=ACCENT_GOLD)
        self.compact_tc_lbl.pack(side="left", padx=(0, 12))

        ttk.Label(row1, text="Name:", style="Panel.TLabel").pack(side="left")
        self.edit_name = ttk.Entry(row1, width=12)

        self.edit_color = ttk.Combobox(row1, values=COLORS, state="readonly", width=9)
        

        panel_btn_opts = dict(bg_color=BG_INPUT, fg_color=FG_TEXT, hover_color=BG_HOVER, active_color=BG_MAIN, font_spec=(9, None), radius=12)
        RoundedButton(row1, text="Apply", width=70, command=self.save_marker_changes, **gold_opts).pack(side="right", padx=(6, 0))
        RoundedButton(row1, text="▼", width=28, command=lambda: self.popup_at_pointer(self.still_menu), **panel_btn_opts).pack(side="right", padx=(2, 0))
        RoundedButton(
            row1, text="📷 Still", width=72,
            command=self.grab_still,
            right_command=self.open_still_menu,
            **panel_btn_opts
        ).pack(side="right", padx=(6, 0))
        RoundedButton(row1, text="Delete", width=66, command=self.delete_selected_markers, **panel_btn_opts).pack(side="right")
        self.edit_color.pack(side="right", padx=(4, 8))
        ttk.Label(row1, text="Color:", style="Panel.TLabel").pack(side="right")
        self.edit_name.pack(side="left", fill="x", expand=True, padx=(4, 8))

        row2 = tk.Frame(self.edit_frame, bg=BG_PANEL)
        row2.pack(fill="x")
        ttk.Label(row2, text="Note:", style="Panel.TLabel").pack(side="left")
        self.edit_note = ttk.Entry(row2)
        self.edit_note.pack(side="left", fill="x", expand=True, padx=(6, 0))
        self.edit_note.bind("<Return>", lambda e: self.save_marker_changes())

        # Barre du bas : statut + options de fenêtre
        self.status_bar = tk.Frame(self.root, bg=BG_MAIN)
        self.compact_btn = RoundedButton(self.status_bar, text="◱ Compact", width=92, command=self.toggle_compact_mode, **std_opts)
        self.compact_btn.pack(side="right")
        RoundedButton(self.status_bar, text="A+", width=34, command=lambda: self.change_font_scale(0.1), **std_opts).pack(side="right", padx=(2, 6))
        RoundedButton(self.status_bar, text="A-", width=34, command=lambda: self.change_font_scale(-0.1), **std_opts).pack(side="right", padx=(4, 0))
        self.topmost_var = tk.BooleanVar(value=self.config.get("topmost", True))
        self.root.attributes("-topmost", self.topmost_var.get())
        ttk.Checkbutton(self.status_bar, text="Pin", variable=self.topmost_var,
                        command=lambda: self.root.attributes("-topmost", self.topmost_var.get())).pack(side="right", padx=(0, 6))
        self.status_lbl = ttk.Label(self.status_bar, text="0 markers shown", style="Status.TLabel")
        self.status_lbl.pack(side="left")

        # Bas de fenêtre réservé en premier, le tableau prend le reste
        self.tree_frame.pack_forget()
        self.edit_frame.pack_forget()
        self.status_bar.pack(side="bottom", fill="x", padx=10, pady=(0, 6))
        self.edit_frame.pack(side="bottom", fill="x", padx=10, pady=(8, 4))
        self.tree_frame.pack(fill="both", expand=True)

    def apply_tree_columns(self):
        # (width, minwidth, anchor, stretch) at 100% text size; scaled with the font
        spec = {
            "done": (46, 46, "center", False), "type": (70, 60, "center", False),
            "tc": (90, 80, "center", False), "duration": (90, 80, "center", False),
            "color": (90, 70, "w", False), "name": (130, 80, "w", True), "note": (180, 80, "w", True),
        }
        for key, (w, mw, anchor, stretch) in spec.items():
            self.tree.column(key, width=round(w * USER_FONT_MULT), minwidth=round(mw * USER_FONT_MULT),
                             anchor=anchor, stretch=stretch)

    def popup_at_pointer(self, menu):
        menu.tk_popup(self.root.winfo_pointerx(), self.root.winfo_pointery())

    def show_help(self):
        messagebox.showinfo(
            "Help",
            "Click ☐/☑: mark as done\nStill ▼ (or right-click): export a still\nCtrl+F: search\nAlt+↑/↓: navigate"
        )

    def open_still_menu(self, event):
        self.still_menu.tk_popup(event.x_root, event.y_root)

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
            self.compact_btn.set_text("❐ Expand")
            self.compact_mode = True
            self.apply_window_constraints()
        else:
            self.bar2.pack(fill="x", padx=10, pady=(3, 8), after=self.bar1)
            self.tree_frame.pack(fill="both", expand=True)
            self.compact_btn.set_text("◱ Compact")
            self.compact_mode = False
            self.root.geometry(self.saved_full_geometry)
            self.apply_window_constraints()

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
        # try/finally: the timer is always rescheduled, even if one refresh fails,
        # otherwise a single error would stop the sync for good.
        try:
            if not self.is_inline_editing:
                try:
                    focused = self.root.focus_get()
                except KeyError:  # open combobox dropdown: Tk cannot resolve it
                    focused = None
                if focused not in (self.edit_name, self.edit_note):
                    self.refresh_markers(force=False)
        except Exception:
            self.log_error()
        finally:
            self.root.after(2000, self.schedule_auto_refresh)

    def log_error(self):
        try:
            import traceback
            path = os.path.join(os.path.expanduser("~"), ".resolve_marker_manager_error.log")
            with open(path, "a", encoding="utf-8") as f:
                f.write(time.strftime("%Y-%m-%d %H:%M:%S") + "\n" + traceback.format_exc() + "\n")
        except Exception:
            pass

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
                "type": "Timeline", "track_idx": 0, "target": timeline, "offset": offset, "abs_frame": abs_frame,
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
                    if (clip_start - 1) <= abs_frame <= (clip_end + 1):
                        abs_frame = max(clip_start, min(clip_end, abs_frame))
                        col = info.get("color", "Blue")
                        cdata = info.get("customData", "")
                        is_done, orig_col, _ = self.parse_done_metadata(cdata, col)
                        raw_m_name = info.get("name", "")
                        display_name = f"{raw_m_name} [{clip_name}]".strip() if raw_m_name else f"[{clip_name}]"
                        new_data.append({
                            "type": f"Clip (V{track_idx})", "track_idx": track_idx, "target": item,
                            "offset": m_frame, "abs_frame": abs_frame,
                            "tc": self.frames_to_tc(abs_frame, fps), "color": col,
                            "name": display_name, "raw_name": raw_m_name,
                            "note": info.get("note", ""), "duration": info.get("duration", 1),
                            "customData": cdata, "done": is_done, "orig_color": orig_col
                        })

        new_data.sort(key=lambda x: (x["abs_frame"], x["track_idx"], x["offset"]))
        signature = [timeline.GetName()] + [(m["type"], m["abs_frame"], m["color"], m["name"], m["note"], m["done"], m["duration"]) for m in new_data]

        if not force and signature == self.last_state_signature:
            return

        self.last_state_signature = signature
        self.markers_data = new_data
        self.update_color_menu_counts()
        self.populate_tree()

    def format_duration(self, frames, fps):
        """Adaptive: only non-zero units (1h 2m 30s 12f). A 1-frame marker shows as —."""
        frames = int(frames)
        if frames <= 1:
            return "—"
        f = int(round(fps))
        secs, fr = divmod(frames, f)
        mins, sec = divmod(secs, 60)
        hrs, mins = divmod(mins, 60)
        parts = [f"{v}{u}" for v, u in ((hrs, "h"), (mins, "m"), (sec, "s"), (fr, "f")) if v]
        return " ".join(parts) if parts else "0f"

    def sort_markers(self, markers):
        keys = {
            "done": lambda m: m["done"],
            "type": lambda m: (m["track_idx"], m["type"]),
            "tc": lambda m: m["abs_frame"],
            "duration": lambda m: int(m["duration"]),
            "color": lambda m: m["color"].lower(),
            "name": lambda m: m["name"].lower(),
            "note": lambda m: m["note"].lower(),
        }
        if self.sort_col in keys:
            markers.sort(key=keys[self.sort_col], reverse=self.sort_desc)

    def on_heading_click(self, col):
        # Click cycle: ascending, descending, back to timeline order
        if self.sort_col != col:
            self.sort_col, self.sort_desc = col, False
        elif not self.sort_desc:
            self.sort_desc = True
        else:
            self.sort_col, self.sort_desc = None, False
        for key, label in self.heading_labels.items():
            arrow = (" ▼" if self.sort_desc else " ▲") if key == self.sort_col else ""
            self.tree.heading(key, text=label + arrow)
        self.populate_tree()

    def populate_tree(self):
        key = lambda m: (m["type"], m["offset"], m["abs_frame"])
        prev_keys = {key(self.filtered_markers[int(i)]) for i in self.tree.selection()
                     if int(i) < len(self.filtered_markers)}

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

            self.filtered_markers.append(m)

        self.sort_markers(self.filtered_markers)
        fps = float(self.timeline.GetSetting("timelineFrameRate"))
        for idx, m in enumerate(self.filtered_markers):
            parity = "even" if idx % 2 == 0 else "odd"
            row_tag = f"done_{parity}" if m["done"] else f"{m['color']}_{parity}"
            done_icon = "☑" if m["done"] else "☐"
            color_label = f" ■ {m['color']}"
            self.tree.insert("", "end", iid=str(idx), tags=(row_tag,), values=(
                done_icon, m["type"], m["tc"], self.format_duration(m["duration"], fps), color_label, m["name"], m["note"]
            ))

        self.status_lbl.configure(
            text=f"{len(self.filtered_markers)} shown of {len(self.markers_data)}  •  {done_count} done"
        )

        valid_prev = [str(i) for i, m in enumerate(self.filtered_markers) if key(m) in prev_keys]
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
        if not row_id or col_id not in ("#5", "#6", "#7"):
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

        if col_id == "#5":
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

        field = "name" if col_id == "#6" else "note"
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

    def get_active_video_item_any_track(self, abs_frame):
        if not hasattr(self, "timeline"):
            return None
        curr = self.timeline.GetCurrentVideoItem()
        if curr:
            return curr
        video_tracks = self.timeline.GetTrackCount("video")
        for track_idx in range(video_tracks, 0, -1):
            items = self.timeline.GetItemListInTrack("video", track_idx) or []
            for item in items:
                if item.GetStart() <= abs_frame < item.GetEnd():
                    return item
        return None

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
            item = self.get_active_video_item_any_track(abs_frame)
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

    # --- Capture & Export de Still nommée avec TC + Nom du marqueur ---
    def get_still_label_info(self):
        tc = self.timeline.GetCurrentTimecode() if hasattr(self, "timeline") else "00:00:00:00"
        marker_name = ""
        if self.selected_marker and self.selected_marker.get("tc") == tc:
            marker_name = self.selected_marker.get("raw_name") or self.selected_marker.get("note") or ""
        else:
            for m in self.markers_data:
                if m.get("tc") == tc:
                    marker_name = m.get("raw_name") or m.get("note") or ""
                    break

        safe_tc = tc.replace(":", "-").replace(";", "-")
        safe_name = re.sub(r'[\\/*?:"<>|]', "_", marker_name).strip()
        file_prefix = f"{safe_tc}_{safe_name}" if safe_name else safe_tc
        return file_prefix, file_prefix

    def grab_still(self):
        if not hasattr(self, "timeline"):
            return None
        still = self.timeline.GrabStill()
        if still:
            gallery_label, _ = self.get_still_label_info()
            try:
                pm = self.resolve.GetProjectManager()
                project = pm.GetCurrentProject()
                gallery = project.GetGallery()
                album = gallery.GetCurrentStillAlbum()
                if album:
                    album.SetLabel(still, gallery_label)
            except Exception:
                pass
        return still

    def grab_and_export_still(self, fmt="png"):
        if not hasattr(self, "timeline"):
            return
        folder = filedialog.askdirectory(title=f"Choose export folder ({fmt.upper()})")
        if not folder:
            return

        still = self.grab_still()
        if not still:
            messagebox.showerror("Error", "Unable to grab still from the timeline.")
            return

        _, file_prefix = self.get_still_label_info()
        try:
            pm = self.resolve.GetProjectManager()
            project = pm.GetCurrentProject()
            gallery = project.GetGallery()
            album = gallery.GetCurrentStillAlbum()
            if album:
                album.ExportStills([still], folder, file_prefix, fmt)
                messagebox.showinfo("Still exported", f"Still exported as:\n{file_prefix}.{fmt}")
        except Exception as e:
            messagebox.showerror("Export error", f"Failed to export still:\n{e}")

    # --- Export / Import CSV (avec support complet des marqueurs de Clips) ---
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

    def find_clip_for_import(self, abs_frame, preferred_track=None, clip_hint=None):
        video_tracks = self.timeline.GetTrackCount("video")
        track_order = []
        if preferred_track and 1 <= preferred_track <= video_tracks:
            track_order.append(preferred_track)
        for t in range(1, video_tracks + 1):
            if t not in track_order:
                track_order.append(t)

        candidates = []
        for t_idx in track_order:
            items = self.timeline.GetItemListInTrack("video", t_idx) or []
            for item in items:
                if item.GetStart() <= abs_frame <= item.GetEnd():
                    candidates.append((t_idx, item))

        if not candidates:
            return None

        if clip_hint:
            for t_idx, item in candidates:
                if item.GetName() == clip_hint:
                    return item

        if preferred_track:
            for t_idx, item in candidates:
                if t_idx == preferred_track:
                    return item

        return candidates[0][1]

    def import_csv(self):
        path = filedialog.askopenfilename(filetypes=[("CSV file", "*.csv")], title="Import markers (Timecode;Color;Name;Note)")
        if not path or not hasattr(self, "timeline"):
            return
        fps = float(self.timeline.GetSetting("timelineFrameRate"))
        start_frame = self.timeline.GetStartFrame()
        clip_imported = 0
        tl_imported = 0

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

                raw_name_field = (row.get("Nom") or row.get("Name") or "").strip()
                note = (row.get("Note") or row.get("Notes") or "").strip()
                type_field = (row.get("Type") or row.get("type") or "Timeline").strip()

                done_raw = (row.get("Fait") or row.get("Done") or "").strip().lower()
                is_done = done_raw in ("oui", "yes", "1", "true", "x", "☑")

                cdata = ""
                if is_done:
                    done_col = self.done_color_var.get() or "Cream"
                    cdata = self.build_done_metadata(True, col, "")
                    col = done_col

                if type_field.lower().startswith("clip"):
                    track_match = re.search(r"V(\d+)", type_field, re.IGNORECASE)
                    preferred_track = int(track_match.group(1)) if track_match else None

                    clip_hint = None
                    clean_name = raw_name_field
                    bracket_match = re.search(r"\s*\[([^\]]+)\]$", raw_name_field)
                    if bracket_match:
                        clip_hint = bracket_match.group(1).strip()
                        clean_name = raw_name_field[:bracket_match.start()].strip()

                    target_clip = self.find_clip_for_import(abs_frame, preferred_track, clip_hint)
                    if target_clip:
                        m_frame = target_clip.GetLeftOffset() + (abs_frame - target_clip.GetStart())
                        target_clip.AddMarker(m_frame, col, clean_name, note, 1, cdata)
                        clip_imported += 1
                        continue

                self.timeline.AddMarker(abs_frame - start_frame, col, raw_name_field, note, 1, cdata)
                tl_imported += 1

        self.refresh_markers(force=True)
        total = clip_imported + tl_imported
        messagebox.showinfo(
            "Import complete",
            f"{total} marker(s) imported:\n• {clip_imported} Clip marker(s)\n• {tl_imported} Timeline marker(s)"
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = MarkerManagerApp(root)
    root.mainloop()
