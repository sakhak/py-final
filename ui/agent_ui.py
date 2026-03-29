"""
ui/agent_ui.py - Module 3: Sales Agent Management UI
"""
import tkinter as tk
from tkinter import ttk, messagebox
from ui.styles import *
from services.agent_service import AgentService
from models.agent import Agent


class AgentUI(ttk.Frame):
    """UI panel for Sales Agent Management."""

    def __init__(self, parent):
        super().__init__(parent)
        self.configure(style="TFrame")
        self._svc = AgentService()
        self._build_ui()
        self._load()

    # ── Layout ────────────────────────────────────────────────────────────────

    def _build_ui(self):
        bar = tk.Frame(self, bg=NAV_BG, pady=10)
        bar.pack(fill="x")
        tk.Label(bar, text="👤  Sales Agent Management",
                 bg=NAV_BG, fg="white", font=FONT_H1).pack(side="left", padx=16)

        btn_bar = ttk.Frame(self)
        btn_bar.pack(fill="x", padx=10, pady=6)
        ttk.Button(btn_bar, text="＋ Add Agent",  style="Acc.TButton",
                   command=self._add).pack(side="left", padx=2)
        ttk.Button(btn_bar, text="✎ Edit",        style="Neu.TButton",
                   command=self._edit).pack(side="left", padx=2)
        ttk.Button(btn_bar, text="✕ Delete",      style="Del.TButton",
                   command=self._delete).pack(side="left", padx=2)
        ttk.Button(btn_bar, text="↺ Refresh",     style="Neu.TButton",
                   command=self._load).pack(side="right", padx=2)

        # Agent list
        cols = [
            ("id",       "ID",             45),
            ("name",     "Name",          160),
            ("phone",    "Phone",         120),
            ("email",    "Email",         180),
            ("rate",     "Commission %",  110),
            ("hired",    "Hire Date",      90),
            ("active",   "Status",         80),
        ]
        self._tree = make_treeview(self, cols, height=14)

        # Performance table
        perf_lf = ttk.LabelFrame(self, text="  Agent Performance  ", padding=6)
        perf_lf.pack(fill="x", padx=10, pady=(4, 8))
        pcols = [
            ("name",       "Agent",          160),
            ("contracts",  "# Contracts",    110),
            ("revenue",    "Total Revenue($)", 130),
            ("rate",       "Commission %",   110),
            ("earned",     "Commission Earned($)", 140),
        ]
        self._perf_tree = make_treeview(perf_lf, pcols, height=6)

    # ── Data ──────────────────────────────────────────────────────────────────

    def _load(self):
        for row in self._tree.get_children():
            self._tree.delete(row)
        for i, a in enumerate(self._svc.get_all()):
            tag = "even" if i % 2 == 0 else "odd"
            self._tree.insert("", "end", values=(
                a.id, a.name, a.phone, a.email,
                f"{a.commission_rate}%", a.hire_date,
                "✅ Active" if a.is_active else "❌ Inactive",
            ), tags=(tag,))
        self._load_performance()

    def _load_performance(self):
        for row in self._perf_tree.get_children():
            self._perf_tree.delete(row)
        for i, p in enumerate(self._svc.get_performance()):
            tag = "even" if i % 2 == 0 else "odd"
            self._perf_tree.insert("", "end", values=(
                p["name"],
                int(p["total_contracts"]),
                f"{p['total_revenue']:,.0f}",
                f"{p['commission_rate']}%",
                f"{p['commission_earned']:,.2f}",
            ), tags=(tag,))

    # ── CRUD ──────────────────────────────────────────────────────────────────

    def _add(self):
        _AgentDialog(self, title="Add Agent", agent=None, on_save=self._save)

    def _edit(self):
        sel = self._tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select an agent first.")
            return
        aid   = int(self._tree.item(sel[0])["values"][0])
        agent = self._svc.get_by_id(aid)
        _AgentDialog(self, title="Edit Agent", agent=agent, on_save=self._save)

    def _save(self, agent: Agent):
        if self._svc.save(agent):
            self._load()

    def _delete(self):
        sel = self._tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select an agent first.")
            return
        aid = int(self._tree.item(sel[0])["values"][0])
        if messagebox.askyesno("Delete", "Delete this agent?"):
            self._svc.delete(aid)
            self._load()


# ── Dialog ─────────────────────────────────────────────────────────────────────

class _AgentDialog(tk.Toplevel):
    def __init__(self, parent, title, agent: Agent | None, on_save):
        super().__init__(parent)
        self.title(title)
        self.resizable(False, False)
        self.configure(bg=CARD_BG)
        self.grab_set()
        self._agent   = agent
        self._on_save = on_save
        self._build()
        if agent:
            self._populate(agent)
        self.transient(parent)
        self.wait_window()

    def _build(self):
        f = ttk.Frame(self, style="Card.TFrame", padding=16)
        f.pack(fill="both", expand=True)
        f.columnconfigure(1, weight=1)

        self._name_var   = tk.StringVar()
        self._phone_var  = tk.StringVar()
        self._email_var  = tk.StringVar()
        self._rate_var   = tk.DoubleVar(value=3.0)
        self._hired_var  = tk.StringVar()
        self._active_var = tk.BooleanVar(value=True)

        make_form_row(f, "Full Name *",   ttk.Entry, 0, textvariable=self._name_var,  width=28)
        make_form_row(f, "Phone",         ttk.Entry, 1, textvariable=self._phone_var, width=28)
        make_form_row(f, "Email",         ttk.Entry, 2, textvariable=self._email_var, width=28)
        make_form_row(f, "Commission %",  ttk.Entry, 3, textvariable=self._rate_var,  width=12)
        make_form_row(f, "Hire Date",     ttk.Entry, 4, textvariable=self._hired_var, width=14)

        ttk.Label(f, text="Active", background=CARD_BG, font=FONT_REG).grid(
            row=5, column=0, sticky="w", padx=(12,4), pady=5)
        ttk.Checkbutton(f, variable=self._active_var).grid(row=5, column=1, sticky="w")

        btns = ttk.Frame(f, style="Card.TFrame")
        btns.grid(row=6, column=0, columnspan=2, pady=(12,0))
        ttk.Button(btns, text="Save",   style="Acc.TButton",
                   command=self._submit).pack(side="left", padx=4)
        ttk.Button(btns, text="Cancel", style="Neu.TButton",
                   command=self.destroy).pack(side="left", padx=4)

    def _populate(self, a: Agent):
        self._name_var.set(a.name)
        self._phone_var.set(a.phone)
        self._email_var.set(a.email)
        self._rate_var.set(a.commission_rate)
        self._hired_var.set(a.hire_date)
        self._active_var.set(a.is_active)

    def _submit(self):
        name = self._name_var.get().strip()
        if not name:
            messagebox.showerror("Validation", "Name is required.", parent=self)
            return
        try:
            rate = float(self._rate_var.get())
        except ValueError:
            messagebox.showerror("Validation", "Commission must be a number.", parent=self)
            return
        agent = Agent(
            agent_id        = self._agent.id if self._agent else None,
            name            = name,
            phone           = self._phone_var.get(),
            email           = self._email_var.get(),
            commission_rate = rate,
            hire_date       = self._hired_var.get(),
            is_active       = self._active_var.get(),
        )
        self._on_save(agent)
        self.destroy()