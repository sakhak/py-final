"""
main.py - Property Management System
Entry point for the Tkinter GUI Application

Technology Stack:
  - Python 3.14       : OOP, modules, type hints
  - Tkinter           : GUI framework (built-in)
  - SQLite3           : Database (built-in, auto-created)
  - Pandas            : Data analysis in Reports module
  - Matplotlib        : Charts & Graphs in Reports module
  - PyInstaller       : Package to .exe / .app (run: pyinstaller --onefile main.py)

OOP Concepts Demonstrated:
  - Encapsulation  : Private attributes + getters/setters in all models
  - Inheritance    : SaleContract / RentContract extend Contract;
                     All services extend BaseService
  - Polymorphism   : SaleContract.label() vs RentContract.label() override;
                     Each service overrides abstract CRUD methods
  - Abstraction    : BaseModel and BaseService define abstract interfaces;
                     Concrete classes implement details
"""

import sys
import tkinter as tk
from tkinter import ttk

# ── Add project root to path ───────────────────────────────────────────────────
import os
sys.path.insert(0, os.path.dirname(__file__))

from database    import Database
from seed_data   import seed
from ui.styles   import configure_styles, NAV_BG, ACC, BG, CARD_BG, FONT_H1, FONT_SM
from ui          import PropertyUI, ContractUI, AgentUI, FinancialUI, ReportUI


# ──────────────────────────────────────────────────────────────────────────────
class App(tk.Tk):
    """
    Main Application Window.
    Inherits from tk.Tk → Demonstrates Inheritance (OOP).
    """

    APP_TITLE   = "Property Management System  |  PPI Cambodia"
    APP_VERSION = "v1.0.0"
    WIN_SIZE    = "1280x780"

    def __init__(self):
        super().__init__()
        self._setup_window()
        configure_styles()
        self._build_header()
        self._build_notebook()
        self._build_status_bar()

    # ── Window setup ──────────────────────────────────────────────────────────

    def _setup_window(self):
        self.title(self.APP_TITLE)
        self.geometry(self.WIN_SIZE)
        self.minsize(1024, 680)
        self.configure(bg=BG)
        # Centre on screen
        self.update_idletasks()
        x = (self.winfo_screenwidth()  - 1280) // 2
        y = (self.winfo_screenheight() - 780)  // 2
        self.geometry(f"1280x780+{x}+{y}")
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    # ── Header ────────────────────────────────────────────────────────────────

    def _build_header(self):
        header = tk.Frame(self, bg=NAV_BG, pady=0)
        header.pack(fill="x")

        # Logo area
        logo_f = tk.Frame(header, bg=NAV_BG, padx=16, pady=8)
        logo_f.pack(side="left")
        tk.Label(logo_f, text="🏢", bg=NAV_BG, fg=ACC,
                 font=("Segoe UI", 26)).pack(side="left")
        info_f = tk.Frame(logo_f, bg=NAV_BG)
        info_f.pack(side="left", padx=8)
        tk.Label(info_f, text="Property Management System",
                 bg=NAV_BG, fg="white",
                 font=("Segoe UI", 15, "bold")).pack(anchor="w")
        tk.Label(info_f, text="PPI Cambodia  ·  Final Project",
                 bg=NAV_BG, fg="#AAAAAA",
                 font=FONT_SM).pack(anchor="w")

        # Version badge
        tk.Label(header, text=self.APP_VERSION,
                 bg=ACC, fg="white",
                 font=FONT_SM, padx=8, pady=4).pack(side="right", padx=12)

    # ── Notebook tabs ─────────────────────────────────────────────────────────

    def _build_notebook(self):
        self._nb = ttk.Notebook(self)
        self._nb.pack(fill="both", expand=True, padx=0, pady=0)

        tabs = [
            ("🏢  Inventory",        PropertyUI),
            ("📄  Contracts",         ContractUI),
            ("👤  Agents",            AgentUI),
            ("💰  Financial",         FinancialUI),
            ("📊  Reports",           ReportUI),
        ]
        for tab_label, UIClass in tabs:
            frame = UIClass(self._nb)
            self._nb.add(frame, text=tab_label)

        # Refresh contract/financial tabs when switching to them
        self._nb.bind("<<NotebookTabChanged>>", self._on_tab_changed)

    def _on_tab_changed(self, _event=None):
        """Reload data when the user switches tabs."""
        idx = self._nb.index("current")
        tab = self._nb.nametowidget(self._nb.select())
        if hasattr(tab, "load_contracts"):
            tab.load_contracts()

    # ── Status bar ────────────────────────────────────────────────────────────

    def _build_status_bar(self):
        bar = tk.Frame(self, bg="#2C3E50", pady=3)
        bar.pack(fill="x", side="bottom")
        from datetime import date
        tk.Label(bar,
                 text=f"  PPI Cambodia · Property Management System · {date.today()}  ",
                 bg="#2C3E50", fg="#AAAAAA", font=FONT_SM).pack(side="left")
        tk.Label(bar,
                 text="Python · Tkinter · SQLite3 · Pandas · Matplotlib  ",
                 bg="#2C3E50", fg="#AAAAAA", font=FONT_SM).pack(side="right")

    # ── Close ─────────────────────────────────────────────────────────────────

    def _on_close(self):
        Database().close()
        self.destroy()


# ──────────────────────────────────────────────────────────────────────────────
def main():
    # Initialise database (Singleton auto-creates tables)
    db = Database()

    # Seed demo data only on first run (when no properties exist)
    count = db.fetchone("SELECT COUNT(*) AS c FROM properties")
    if count and count["c"] == 0:
        seed()

    # Launch GUI
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()