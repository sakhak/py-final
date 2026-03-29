"""
ui/financial_ui.py - Module 4: Financial & Billing Management UI
"""
import tkinter as tk
from tkinter import ttk, messagebox
from ui.styles import *
from services.financial_service import FinancialService
from services.contract_service  import ContractService
from models.payment import Payment


class FinancialUI(ttk.Frame):
    """UI panel for Financial & Billing Management."""

    def __init__(self, parent):
        super().__init__(parent)
        self.configure(style="TFrame")
        self._svc          = FinancialService()
        self._contract_svc = ContractService()
        self._build_ui()
        self._load()

    # ── Layout ────────────────────────────────────────────────────────────────

    def _build_ui(self):
        bar = tk.Frame(self, bg=NAV_BG, pady=10)
        bar.pack(fill="x")
        tk.Label(bar, text="💰  Financial & Billing Management",
                 bg=NAV_BG, fg="white", font=FONT_H1).pack(side="left", padx=16)

        # KPI cards
        self._kpi_frame = tk.Frame(self, bg=BG, pady=8)
        self._kpi_frame.pack(fill="x", padx=10)

        # Filter bar
        flt = ttk.Frame(self)
        flt.pack(fill="x", padx=10, pady=4)
        ttk.Label(flt, text="Status Filter:").pack(side="left")
        self._status_var = tk.StringVar(value="All")
        for v in ("All", "Paid", "Pending", "Overdue"):
            ttk.Radiobutton(flt, text=v, variable=self._status_var,
                            value=v, command=self._load).pack(side="left", padx=4)

        # Buttons
        btn_bar = ttk.Frame(self)
        btn_bar.pack(fill="x", padx=10, pady=2)
        ttk.Button(btn_bar, text="＋ Add Payment", style="Acc.TButton",
                   command=self._add).pack(side="left", padx=2)
        ttk.Button(btn_bar, text="✎ Edit",         style="Neu.TButton",
                   command=self._edit).pack(side="left", padx=2)
        ttk.Button(btn_bar, text="✕ Delete",       style="Del.TButton",
                   command=self._delete).pack(side="left", padx=2)
        ttk.Button(btn_bar, text="↺ Refresh",      style="Neu.TButton",
                   command=self._load).pack(side="right", padx=2)

        cols = [
            ("id",       "ID",           45),
            ("contract", "Contract",    120),
            ("customer", "Customer",    150),
            ("amount",   "Amount($)",   100),
            ("date",     "Date",         90),
            ("method",   "Method",      110),
            ("status",   "Status",       80),
            ("notes",    "Notes",       160),
        ]
        self._tree = make_treeview(self, cols, height=20)

    # ── Data ──────────────────────────────────────────────────────────────────

    def _load(self):
        self._refresh_kpis()
        for row in self._tree.get_children():
            self._tree.delete(row)
        fstatus = self._status_var.get()
        for i, p in enumerate(self._svc.get_all()):
            if fstatus != "All" and p.status != fstatus:
                continue
            tag = "even" if i % 2 == 0 else "odd"
            # Colour overrides by payment status
            if p.status == "Paid":    st_tag = "paid"
            elif p.status == "Overdue": st_tag = "overdue"
            else:                     st_tag = "pending"
            self._tree.tag_configure("paid",    foreground=SUCCESS)
            self._tree.tag_configure("overdue", foreground=DANGER)
            self._tree.tag_configure("pending", foreground=WARNING)
            self._tree.insert("", "end", values=(
                p.id, p.contract_info, p.customer_name,
                f"{p.amount:,.2f}", p.payment_date,
                p.payment_method, p.status, p.notes,
            ), tags=(tag, st_tag))

    def _refresh_kpis(self):
        for w in self._kpi_frame.winfo_children():
            w.destroy()
        s = self._svc.get_summary()
        cards = [
            ("Total Paid",    f"${s.get('total_paid',0):,.0f}",    SUCCESS),
            ("Pending",       f"${s.get('total_pending',0):,.0f}", WARNING),
            ("Overdue",       f"${s.get('total_overdue',0):,.0f}", DANGER),
            ("# Payments",    str(s.get("total_payments", 0)),      INFO),
        ]
        for title, val, color in cards:
            card = stat_card(self._kpi_frame, title, val, color)
            card.pack(side="left", padx=8, pady=4)

    # ── CRUD ──────────────────────────────────────────────────────────────────

    def _add(self):
        _PaymentDialog(self, title="Add Payment", payment=None,
                       contract_svc=self._contract_svc,
                       on_save=self._save)

    def _edit(self):
        sel = self._tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select a payment first.")
            return
        pid     = int(self._tree.item(sel[0])["values"][0])
        payment = self._svc.get_by_id(pid)
        _PaymentDialog(self, title="Edit Payment", payment=payment,
                       contract_svc=self._contract_svc,
                       on_save=self._save)

    def _save(self, payment: Payment):
        if self._svc.save(payment):
            self._load()

    def _delete(self):
        sel = self._tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select a payment first.")
            return
        pid = int(self._tree.item(sel[0])["values"][0])
        if messagebox.askyesno("Delete", "Delete this payment record?"):
            self._svc.delete(pid)
            self._load()


# ── Dialog ─────────────────────────────────────────────────────────────────────

class _PaymentDialog(tk.Toplevel):
    def __init__(self, parent, title, payment, contract_svc, on_save):
        super().__init__(parent)
        self.title(title)
        self.resizable(False, False)
        self.configure(bg=CARD_BG)
        self.grab_set()
        self._payment      = payment
        self._contract_svc = contract_svc
        self._on_save      = on_save
        self._contracts    = []
        self._build()
        if payment:
            self._populate(payment)
        self.transient(parent)
        self.wait_window()

    def _build(self):
        f = ttk.Frame(self, style="Card.TFrame", padding=16)
        f.pack(fill="both", expand=True)
        f.columnconfigure(1, weight=1)

        self._contracts   = self._contract_svc.get_all()
        cont_labels       = [f"{c.id}: {c.customer_name} [{c.contract_type}]" for c in self._contracts]

        self._cont_var    = tk.StringVar()
        self._amount_var  = tk.StringVar(value="0")
        self._date_var    = tk.StringVar()
        self._method_var  = tk.StringVar(value="Cash")
        self._status_var  = tk.StringVar(value="Paid")
        self._notes_var   = tk.StringVar()

        ttk.Label(f, text="Contract *", background=CARD_BG, font=FONT_REG).grid(
            row=0, column=0, sticky="w", padx=(8,4), pady=5)
        self._cont_cb = ttk.Combobox(f, textvariable=self._cont_var,
                                     values=cont_labels, width=36)
        self._cont_cb.grid(row=0, column=1, sticky="ew", pady=5, padx=(0,8))

        make_form_row(f, "Amount ($) *",     ttk.Entry,    1, textvariable=self._amount_var, width=20)
        make_form_row(f, "Payment Date",     ttk.Entry,    2, textvariable=self._date_var,   width=14)
        make_form_row(f, "Payment Method",   ttk.Combobox, 3,
                      textvariable=self._method_var,
                      values=Payment.METHODS, state="readonly", width=18)
        make_form_row(f, "Status",           ttk.Combobox, 4,
                      textvariable=self._status_var,
                      values=Payment.STATUSES, state="readonly", width=14)
        make_form_row(f, "Notes",            ttk.Entry,    5, textvariable=self._notes_var, width=32)

        btns = ttk.Frame(f, style="Card.TFrame")
        btns.grid(row=6, column=0, columnspan=2, pady=(12,0))
        ttk.Button(btns, text="Save",   style="Acc.TButton",
                   command=self._submit).pack(side="left", padx=4)
        ttk.Button(btns, text="Cancel", style="Neu.TButton",
                   command=self.destroy).pack(side="left", padx=4)

    def _populate(self, p: Payment):
        for i, c in enumerate(self._contracts):
            if c.id == p.contract_id:
                self._cont_cb.current(i)
                break
        self._amount_var.set(str(p.amount))
        self._date_var.set(p.payment_date)
        self._method_var.set(p.payment_method)
        self._status_var.set(p.status)
        self._notes_var.set(p.notes)

    def _submit(self):
        idx = self._cont_cb.current()
        if idx < 0:
            messagebox.showerror("Validation", "Please select a contract.", parent=self)
            return
        try:
            amount = float(self._amount_var.get())
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Validation", "Amount must be a positive number.", parent=self)
            return

        payment = Payment(
            payment_id     = self._payment.id if self._payment else None,
            contract_id    = self._contracts[idx].id,
            amount         = amount,
            payment_date   = self._date_var.get(),
            payment_method = self._method_var.get(),
            status         = self._status_var.get(),
            notes          = self._notes_var.get(),
        )
        self._on_save(payment)
        self.destroy()