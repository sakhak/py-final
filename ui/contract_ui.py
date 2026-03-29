"""
ui/contract_ui.py - Module 2: Buy/Sell & Rental Contract Management UI
"""
import tkinter as tk
from tkinter import ttk, messagebox
from ui.styles import *
from services.contract_service  import ContractService
from services.property_service  import UnitService
from services.agent_service     import AgentService
from models.contract import Contract, SaleContract, RentContract


class ContractUI(ttk.Frame):
    """UI panel for Contract Management (Sale & Rent)."""

    def __init__(self, parent):
        super().__init__(parent)
        self.configure(style="TFrame")
        self._svc      = ContractService()
        self._unit_svc = UnitService()
        self._agent_svc= AgentService()
        self._build_ui()
        self.load_contracts()

    # ── Layout ────────────────────────────────────────────────────────────────

    def _build_ui(self):
        bar = tk.Frame(self, bg=NAV_BG, pady=10)
        bar.pack(fill="x")
        tk.Label(bar, text="📄  Contract Management (Sale & Rent)",
                 bg=NAV_BG, fg="white", font=FONT_H1).pack(side="left", padx=16)

        # Filter bar
        flt = ttk.Frame(self)
        flt.pack(fill="x", padx=10, pady=6)
        ttk.Label(flt, text="Filter:").pack(side="left")
        self._filter_var = tk.StringVar(value="All")
        for v in ("All", "Sale", "Rent"):
            ttk.Radiobutton(flt, text=v, variable=self._filter_var,
                            value=v, command=self.load_contracts).pack(side="left", padx=4)
        ttk.Label(flt, text="Status:").pack(side="left", padx=(12, 0))
        self._status_filter = tk.StringVar(value="All")
        for v in ("All", "Active", "Completed", "Cancelled"):
            ttk.Radiobutton(flt, text=v, variable=self._status_filter,
                            value=v, command=self.load_contracts).pack(side="left", padx=4)

        # Buttons
        btn_bar = ttk.Frame(self)
        btn_bar.pack(fill="x", padx=10, pady=2)
        ttk.Button(btn_bar, text="＋ New Contract",  style="Acc.TButton",
                   command=self._add).pack(side="left", padx=2)
        ttk.Button(btn_bar, text="✎ Edit",          style="Neu.TButton",
                   command=self._edit).pack(side="left", padx=2)
        ttk.Button(btn_bar, text="✕ Delete",        style="Del.TButton",
                   command=self._delete).pack(side="left", padx=2)
        ttk.Button(btn_bar, text="↺ Refresh",       style="Neu.TButton",
                   command=self.load_contracts).pack(side="right", padx=2)

        cols = [
            ("id",       "ID",       45),
            ("type",     "Type",     70),
            ("unit",     "Unit",    200),
            ("customer", "Customer",150),
            ("phone",    "Phone",   110),
            ("agent",    "Agent",   110),
            ("price",    "Price($)",100),
            ("start",    "Start",    90),
            ("end",      "End",      90),
            ("status",   "Status",   90),
            ("date",     "Created",  90),
        ]
        self._tree = make_treeview(self, cols, height=22)

    # ── Data ──────────────────────────────────────────────────────────────────

    def load_contracts(self):
        for row in self._tree.get_children():
            self._tree.delete(row)
        ftype   = self._filter_var.get()
        fstatus = self._status_filter.get()
        for i, c in enumerate(self._svc.get_all()):
            if ftype   != "All" and c.contract_type != ftype:   continue
            if fstatus != "All" and c.status        != fstatus: continue
            tag = "even" if i % 2 == 0 else "odd"
            self._tree.insert("", "end", values=(
                c.id, c.contract_type, c.unit_info,
                c.customer_name, c.customer_phone, c.agent_name or "—",
                f"{c.total_price:,.0f}",
                c.start_date, c.end_date, c.status,
                c.created_at[:10] if c.created_at else "",
            ), tags=(tag,))

    # ── CRUD ──────────────────────────────────────────────────────────────────

    def _add(self):
        _ContractDialog(self, title="New Contract", contract=None,
                        unit_svc=self._unit_svc, agent_svc=self._agent_svc,
                        on_save=self._save)

    def _edit(self):
        sel = self._tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select a contract first.")
            return
        cid      = int(self._tree.item(sel[0])["values"][0])
        contract = self._svc.get_by_id(cid)
        _ContractDialog(self, title="Edit Contract", contract=contract,
                        unit_svc=self._unit_svc, agent_svc=self._agent_svc,
                        on_save=self._save)

    def _save(self, contract: Contract):
        if self._svc.save(contract):
            self.load_contracts()

    def _delete(self):
        sel = self._tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select a contract first.")
            return
        cid = int(self._tree.item(sel[0])["values"][0])
        if messagebox.askyesno("Delete", "Delete this contract? Unit will revert to Available."):
            self._svc.delete(cid)
            self.load_contracts()


# ── Dialog ─────────────────────────────────────────────────────────────────────

class _ContractDialog(tk.Toplevel):
    def __init__(self, parent, title, contract, unit_svc, agent_svc, on_save):
        super().__init__(parent)
        self.title(title)
        self.resizable(False, False)
        self.configure(bg=CARD_BG)
        self.grab_set()
        self._contract  = contract
        self._unit_svc  = unit_svc
        self._agent_svc = agent_svc
        self._on_save   = on_save
        self._units  = []
        self._agents = []
        self._build()
        if contract:
            self._populate(contract)
        self.transient(parent)
        self.wait_window()

    def _build(self):
        f = ttk.Frame(self, style="Card.TFrame", padding=16)
        f.pack(fill="both", expand=True)
        f.columnconfigure(1, weight=1)
        f.columnconfigure(3, weight=1)

        self._type_var   = tk.StringVar(value="Sale")
        self._unit_var   = tk.StringVar()
        self._agent_var  = tk.StringVar()
        self._cust_var   = tk.StringVar()
        self._phone_var  = tk.StringVar()
        self._email_var  = tk.StringVar()
        self._start_var  = tk.StringVar()
        self._end_var    = tk.StringVar()
        self._price_var  = tk.StringVar(value="0")
        self._status_var = tk.StringVar(value="Active")

        # Row 0 – type
        ttk.Label(f, text="Type *", background=CARD_BG, font=FONT_REG).grid(
            row=0, column=0, sticky="w", padx=(8,4), pady=5)
        ttk.Combobox(f, textvariable=self._type_var,
                     values=["Sale","Rent"], state="readonly", width=12).grid(
            row=0, column=1, sticky="w", pady=5)

        # Row 1 – unit
        self._units = self._unit_svc.get_all()
        unit_labels  = [f"{u.property_name} – #{u.unit_number} ({u.status})" for u in self._units]
        ttk.Label(f, text="Unit *", background=CARD_BG, font=FONT_REG).grid(
            row=1, column=0, sticky="w", padx=(8,4), pady=5)
        self._unit_cb = ttk.Combobox(f, textvariable=self._unit_var,
                                     values=unit_labels, width=36)
        self._unit_cb.grid(row=1, column=1, columnspan=3, sticky="ew", pady=5, padx=(0,8))

        # Row 2 – agent
        self._agents = self._agent_svc.get_active()
        agent_labels = ["— None —"] + [f"{a.name} ({a.commission_rate}%)" for a in self._agents]
        ttk.Label(f, text="Agent", background=CARD_BG, font=FONT_REG).grid(
            row=2, column=0, sticky="w", padx=(8,4), pady=5)
        self._agent_cb = ttk.Combobox(f, textvariable=self._agent_var,
                                      values=agent_labels, state="readonly", width=30)
        self._agent_cb.grid(row=2, column=1, columnspan=3, sticky="ew", pady=5, padx=(0,8))
        self._agent_cb.current(0)

        # Row 3 – customer
        ttk.Label(f, text="Customer Name *", background=CARD_BG, font=FONT_REG).grid(
            row=3, column=0, sticky="w", padx=(8,4), pady=5)
        ttk.Entry(f, textvariable=self._cust_var, width=28).grid(
            row=3, column=1, sticky="ew", pady=5)
        ttk.Label(f, text="Phone", background=CARD_BG, font=FONT_REG).grid(
            row=3, column=2, sticky="w", padx=(8,4), pady=5)
        ttk.Entry(f, textvariable=self._phone_var, width=18).grid(
            row=3, column=3, sticky="ew", pady=5, padx=(0,8))

        # Row 4 – email
        ttk.Label(f, text="Email", background=CARD_BG, font=FONT_REG).grid(
            row=4, column=0, sticky="w", padx=(8,4), pady=5)
        ttk.Entry(f, textvariable=self._email_var, width=28).grid(
            row=4, column=1, sticky="ew", pady=5)
        ttk.Label(f, text="Price ($) *", background=CARD_BG, font=FONT_REG).grid(
            row=4, column=2, sticky="w", padx=(8,4), pady=5)
        ttk.Entry(f, textvariable=self._price_var, width=18).grid(
            row=4, column=3, sticky="ew", pady=5, padx=(0,8))

        # Row 5 – dates
        ttk.Label(f, text="Start Date", background=CARD_BG, font=FONT_REG).grid(
            row=5, column=0, sticky="w", padx=(8,4), pady=5)
        ttk.Entry(f, textvariable=self._start_var, width=14).grid(
            row=5, column=1, sticky="w", pady=5)
        ttk.Label(f, text="End Date", background=CARD_BG, font=FONT_REG).grid(
            row=5, column=2, sticky="w", padx=(8,4), pady=5)
        ttk.Entry(f, textvariable=self._end_var, width=14).grid(
            row=5, column=3, sticky="w", pady=5, padx=(0,8))

        # Row 6 – status
        ttk.Label(f, text="Status", background=CARD_BG, font=FONT_REG).grid(
            row=6, column=0, sticky="w", padx=(8,4), pady=5)
        ttk.Combobox(f, textvariable=self._status_var,
                     values=["Active","Completed","Cancelled"],
                     state="readonly", width=14).grid(row=6, column=1, sticky="w", pady=5)

        # Buttons
        btns = ttk.Frame(f, style="Card.TFrame")
        btns.grid(row=7, column=0, columnspan=4, pady=(14,0))
        ttk.Button(btns, text="Save",   style="Acc.TButton",
                   command=self._submit).pack(side="left", padx=4)
        ttk.Button(btns, text="Cancel", style="Neu.TButton",
                   command=self.destroy).pack(side="left", padx=4)

    def _populate(self, c: Contract):
        self._type_var.set(c.contract_type)
        self._cust_var.set(c.customer_name)
        self._phone_var.set(c.customer_phone)
        self._email_var.set(c.customer_email)
        self._start_var.set(c.start_date)
        self._end_var.set(c.end_date)
        self._price_var.set(str(c.total_price))
        self._status_var.set(c.status)
        # Unit
        for i, u in enumerate(self._units):
            if u.id == c.unit_id:
                self._unit_cb.current(i)
                break
        # Agent
        if c.agent_id:
            for i, a in enumerate(self._agents):
                if a.id == c.agent_id:
                    self._agent_cb.current(i + 1)
                    break

    def _submit(self):
        unit_idx = self._unit_cb.current()
        cust     = self._cust_var.get().strip()
        if unit_idx < 0 or not cust:
            messagebox.showerror("Validation", "Unit and Customer Name are required.", parent=self)
            return
        try:
            price = float(self._price_var.get())
        except ValueError:
            messagebox.showerror("Validation", "Price must be a number.", parent=self)
            return

        unit     = self._units[unit_idx]
        agent_id = None
        ag_idx   = self._agent_cb.current()
        if ag_idx > 0 and ag_idx - 1 < len(self._agents):
            agent_id = self._agents[ag_idx - 1].id

        kwargs = dict(
            contract_id    = self._contract.id if self._contract else None,
            unit_id        = unit.id,
            agent_id       = agent_id,
            customer_name  = cust,
            customer_phone = self._phone_var.get(),
            customer_email = self._email_var.get(),
            start_date     = self._start_var.get(),
            end_date       = self._end_var.get(),
            total_price    = price,
            status         = self._status_var.get(),
        )
        if self._type_var.get() == "Sale":
            contract = SaleContract(**kwargs)
        else:
            contract = RentContract(**kwargs)

        self._on_save(contract)
        self.destroy()