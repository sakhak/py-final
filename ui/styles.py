"""
ui/styles.py - Shared colour palette, ttk style config, and helper factories.
"""
import tkinter as tk
from tkinter import ttk

# ── Colour palette ─────────────────────────────────────────────────────────────
NAV_BG   = "#1B2B4B"   # dark navy  (header / sidebar)
ACC      = "#FF6B35"   # orange     (buttons, highlights)
ACC2     = "#E85D04"   # dark orange (hover)
BG       = "#F0F2F5"   # light grey (main background)
CARD_BG  = "#FFFFFF"   # white      (card / frame)
TXT      = "#1B2B4B"   # dark text
TXT_MUTE = "#6C757D"   # muted text
SUCCESS  = "#28A745"
WARNING  = "#FFC107"
DANGER   = "#DC3545"
INFO     = "#17A2B8"

FONT_H1  = ("Segoe UI", 18, "bold")
FONT_H2  = ("Segoe UI", 14, "bold")
FONT_H3  = ("Segoe UI", 11, "bold")
FONT_REG = ("Segoe UI", 10)
FONT_SM  = ("Segoe UI", 9)


def configure_styles():
    """Apply custom ttk styles globally."""
    s = ttk.Style()
    s.theme_use("clam")

    # Notebook tabs
    s.configure("TNotebook",        background=BG,     borderwidth=0)
    s.configure("TNotebook.Tab",    background=NAV_BG, foreground="white",
                padding=[16, 8],    font=FONT_H3)
    s.map("TNotebook.Tab",
          background=[("selected", ACC)],
          foreground=[("selected", "white")])

    # Treeview
    s.configure("Treeview",         background=CARD_BG, fieldbackground=CARD_BG,
                rowheight=28,       font=FONT_REG,       foreground=TXT)
    s.configure("Treeview.Heading", background=NAV_BG,  foreground="white",
                font=FONT_H3,       relief="flat")
    s.map("Treeview",               background=[("selected", ACC)],
          foreground=[("selected", "white")])

    # Buttons
    s.configure("Acc.TButton",      background=ACC,    foreground="white",
                font=FONT_H3,       borderwidth=0,     padding=[14, 7])
    s.map("Acc.TButton",            background=[("active", ACC2)])

    s.configure("Del.TButton",      background=DANGER, foreground="white",
                font=FONT_H3,       borderwidth=0,     padding=[14, 7])
    s.map("Del.TButton",            background=[("active", "#b02a37")])

    s.configure("Neu.TButton",      background="#6C757D", foreground="white",
                font=FONT_H3,       borderwidth=0,     padding=[14, 7])
    s.map("Neu.TButton",            background=[("active", "#5a6268")])

    s.configure("Nav.TButton",      background=NAV_BG, foreground="white",
                font=FONT_REG,      borderwidth=0,     padding=[10, 6])
    s.map("Nav.TButton",            background=[("active", ACC)])

    # Labels
    s.configure("Header.TLabel",    background=NAV_BG, foreground="white",
                font=FONT_H1)
    s.configure("Title.TLabel",     background=BG,     foreground=TXT,
                font=FONT_H2)
    s.configure("Muted.TLabel",     background=CARD_BG, foreground=TXT_MUTE,
                font=FONT_SM)

    # Entry & Combobox
    s.configure("TEntry",           padding=[6, 4], font=FONT_REG)
    s.configure("TCombobox",        padding=[6, 4], font=FONT_REG)

    # Frame
    s.configure("Card.TFrame",      background=CARD_BG, relief="flat")
    s.configure("TFrame",           background=BG)
    s.configure("TLabelframe",      background=CARD_BG)
    s.configure("TLabelframe.Label",background=CARD_BG, foreground=TXT, font=FONT_H3)


# ── Re-usable widget factories ─────────────────────────────────────────────────

def make_treeview(parent, columns: list[tuple], height: int = 15) -> ttk.Treeview:
    """
    Create a styled Treeview with scrollbars.
    columns = [(col_id, heading, width), ...]
    Returns the Treeview widget (already packed inside a wrapper frame).
    """
    wrapper = ttk.Frame(parent, style="Card.TFrame")
    wrapper.pack(fill="both", expand=True, padx=10, pady=6)

    col_ids = [c[0] for c in columns]
    tree = ttk.Treeview(wrapper, columns=col_ids, show="headings", height=height)

    # Alternating row colours
    tree.tag_configure("odd",  background="#F8F9FA")
    tree.tag_configure("even", background=CARD_BG)

    for col_id, heading, width in columns:
        tree.heading(col_id, text=heading)
        tree.column(col_id,  width=width, minwidth=40, anchor="center")

    vsb = ttk.Scrollbar(wrapper, orient="vertical",   command=tree.yview)
    hsb = ttk.Scrollbar(wrapper, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

    tree.grid(row=0, column=0, sticky="nsew")
    vsb.grid(row=0,  column=1, sticky="ns")
    hsb.grid(row=1,  column=0, sticky="ew")
    wrapper.rowconfigure(0,    weight=1)
    wrapper.columnconfigure(0, weight=1)

    return tree


def make_form_row(parent, label: str, widget_factory, row: int, **kw):
    """
    Place a label + widget pair in a grid form.
    Returns the created widget.
    """
    ttk.Label(parent, text=label, background=CARD_BG,
              font=FONT_REG, foreground=TXT).grid(
        row=row, column=0, sticky="w", padx=(12, 8), pady=5)
    w = widget_factory(parent, **kw)
    w.grid(row=row, column=1, sticky="ew", padx=(0, 12), pady=5)
    return w


def stat_card(parent, title: str, value: str, color: str = NAV_BG) -> ttk.Frame:
    """Create a small KPI card widget."""
    card = tk.Frame(parent, bg=color, padx=14, pady=10)
    tk.Label(card, text=value, bg=color, fg="white",
             font=("Segoe UI", 22, "bold")).pack()
    tk.Label(card, text=title, bg=color, fg="#CCCCCC",
             font=FONT_SM).pack()
    return card