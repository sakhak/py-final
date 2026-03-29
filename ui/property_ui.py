"""
ui/property_ui.py - Module 1: Property & Unit Management UI
"""
import tkinter as tk
from tkinter import ttk, messagebox
from ui.styles import *
from services.property_service import PropertyService, UnitService
from models.property import Property, Unit


class PropertyUI(ttk.Frame):
    """UI panel for Property & Unit Inventory Management."""

    def __init__(self, parent):
        super().__init__(parent)
        self.configure(style="TFrame")
        self._prop_svc = PropertyService()
        self._unit_svc = UnitService()
        self._sel_prop_id = None
        self._build_ui()
        self._load_properties()

    # ── Layout ────────────────────────────────────────────────────────────────

    def _build_ui(self):
        # Title bar
        bar = tk.Frame(self, bg=NAV_BG, pady=10)
        bar.pack(fill="x")
        tk.Label(bar, text="🏢  Property & Unit Management",
                 bg=NAV_BG, fg="white", font=FONT_H1).pack(side="left", padx=16)

        # Main pane: left = properties, right = units
        pane = ttk.PanedWindow(self, orient="horizontal")
        pane.pack(fill="both", expand=True, padx=8, pady=8)

        # ── Left: Properties ──────────────────────────────────────────────────
        left = ttk.LabelFrame(pane, text="  Properties  ", padding=6)
        pane.add(left, weight=1)

        btn_bar = ttk.Frame(left)
        btn_bar.pack(fill="x", pady=(0, 4))
        ttk.Button(btn_bar, text="＋ Add",    style="Acc.TButton",
                   command=self._add_property).pack(side="left", padx=2)
        ttk.Button(btn_bar, text="✎ Edit",   style="Neu.TButton",
                   command=self._edit_property).pack(side="left", padx=2)
        ttk.Button(btn_bar, text="✕ Delete", style="Del.TButton",
                   command=self._del_property).pack(side="left", padx=2)

        cols = [("id","ID",40),("name","Property Name",160),
                ("type","Type",110),("location","Location",130)]
        self._prop_tree = make_treeview(left, cols, height=20)
        self._prop_tree.bind("<<TreeviewSelect>>", self._on_prop_select)

        # ── Right: Units ──────────────────────────────────────────────────────
        right = ttk.LabelFrame(pane, text="  Units  ", padding=6)
        pane.add(right, weight=2)

        btn_bar2 = ttk.Frame(right)
        btn_bar2.pack(fill="x", pady=(0, 4))
        ttk.Button(btn_bar2, text="＋ Add Unit",    style="Acc.TButton",
                   command=self._add_unit).pack(side="left", padx=2)
        ttk.Button(btn_bar2, text="✎ Edit Unit",   style="Neu.TButton",
                   command=self._edit_unit).pack(side="left", padx=2)
        ttk.Button(btn_bar2, text="✕ Delete Unit", style="Del.TButton",
                   command=self._del_unit).pack(side="left", padx=2)
        ttk.Button(btn_bar2, text="↺ Refresh",     style="Neu.TButton",
                   command=self._refresh_units).pack(side="right", padx=2)

        ucols = [("id","ID",40),("unit_no","Unit #",70),("floor","Floor",50),
                 ("size","Size(sqm)",80),("bed","Bed",50),("bath","Bath",50),
                 ("price","Price($)",100),("status","Status",90)]
        self._unit_tree = make_treeview(right, ucols, height=20)

    # ── Property CRUD ─────────────────────────────────────────────────────────

    def _load_properties(self):
        for row in self._prop_tree.get_children():
            self._prop_tree.delete(row)
        for i, p in enumerate(self._prop_svc.get_all()):
            tag = "even" if i % 2 == 0 else "odd"
            self._prop_tree.insert("", "end",
                values=(p.id, p.name, p.property_type, p.location), tags=(tag,))

    def _on_prop_select(self, _event=None):
        sel = self._prop_tree.selection()
        if sel:
            self._sel_prop_id = int(self._prop_tree.item(sel[0])["values"][0])
            self._refresh_units()

    def _refresh_units(self):
        for row in self._unit_tree.get_children():
            self._unit_tree.delete(row)
        if self._sel_prop_id is None:
            return
        for i, u in enumerate(self._unit_svc.get_by_property(self._sel_prop_id)):
            tag = "even" if i % 2 == 0 else "odd"
            self._unit_tree.insert("", "end",
                values=(u.id, u.unit_number, u.floor, u.size_sqm,
                        u.bedrooms, u.bathrooms, f"{u.price:,.0f}", u.status),
                tags=(tag,))

    def _add_property(self):
        _PropertyDialog(self, title="Add Property", prop=None,
                        on_save=self._save_property)

    def _edit_property(self):
        sel = self._prop_tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select a property first.")
            return
        pid = int(self._prop_tree.item(sel[0])["values"][0])
        prop = self._prop_svc.get_by_id(pid)
        _PropertyDialog(self, title="Edit Property", prop=prop,
                        on_save=self._save_property)

    def _save_property(self, prop: Property):
        if self._prop_svc.save(prop):
            self._load_properties()

    def _del_property(self):
        sel = self._prop_tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select a property first.")
            return
        pid = int(self._prop_tree.item(sel[0])["values"][0])
        if messagebox.askyesno("Delete", "Delete this property and ALL its units?"):
            self._prop_svc.delete(pid)
            self._sel_prop_id = None
            self._load_properties()
            self._refresh_units()

    # ── Unit CRUD ─────────────────────────────────────────────────────────────

    def _add_unit(self):
        if self._sel_prop_id is None:
            messagebox.showwarning("Select", "Select a property first.")
            return
        _UnitDialog(self, title="Add Unit", unit=None,
                    property_id=self._sel_prop_id,
                    on_save=self._save_unit)

    def _edit_unit(self):
        sel = self._unit_tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select a unit first.")
            return
        uid  = int(self._unit_tree.item(sel[0])["values"][0])
        unit = self._unit_svc.get_by_id(uid)
        _UnitDialog(self, title="Edit Unit", unit=unit,
                    property_id=self._sel_prop_id,
                    on_save=self._save_unit)

    def _save_unit(self, unit: Unit):
        if self._unit_svc.save(unit):
            self._refresh_units()

    def _del_unit(self):
        sel = self._unit_tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select a unit first.")
            return
        uid = int(self._unit_tree.item(sel[0])["values"][0])
        if messagebox.askyesno("Delete", "Delete this unit?"):
            self._unit_svc.delete(uid)
            self._refresh_units()


# ── Dialogs ────────────────────────────────────────────────────────────────────

class _PropertyDialog(tk.Toplevel):
    def __init__(self, parent, title: str, prop: Property | None, on_save):
        super().__init__(parent)
        self.title(title)
        self.resizable(False, False)
        self.configure(bg=CARD_BG)
        self.grab_set()
        self._prop    = prop
        self._on_save = on_save
        self._build()
        if prop:
            self._populate(prop)
        self.transient(parent)
        self.wait_window()

    def _build(self):
        f = ttk.Frame(self, style="Card.TFrame", padding=16)
        f.pack(fill="both", expand=True)
        f.columnconfigure(1, weight=1)

        self._name_var  = tk.StringVar()
        self._type_var  = tk.StringVar(value=Property.TYPES[0])
        self._loc_var   = tk.StringVar()
        self._desc_var  = tk.StringVar()

        make_form_row(f, "Property Name *", ttk.Entry, 0,
                      textvariable=self._name_var, width=32)
        make_form_row(f, "Type *", ttk.Combobox, 1,
                      textvariable=self._type_var,
                      values=Property.TYPES, state="readonly", width=30)
        make_form_row(f, "Location *", ttk.Entry, 2,
                      textvariable=self._loc_var, width=32)
        make_form_row(f, "Description", ttk.Entry, 3,
                      textvariable=self._desc_var, width=32)

        btns = ttk.Frame(f, style="Card.TFrame")
        btns.grid(row=4, column=0, columnspan=2, pady=(12, 0))
        ttk.Button(btns, text="Save",   style="Acc.TButton",
                   command=self._submit).pack(side="left", padx=4)
        ttk.Button(btns, text="Cancel", style="Neu.TButton",
                   command=self.destroy).pack(side="left", padx=4)

    def _populate(self, p: Property):
        self._name_var.set(p.name)
        self._type_var.set(p.property_type)
        self._loc_var.set(p.location)
        self._desc_var.set(p.description)

    def _submit(self):
        name = self._name_var.get().strip()
        loc  = self._loc_var.get().strip()
        if not name or not loc:
            messagebox.showerror("Validation", "Name and Location are required.", parent=self)
            return
        prop = Property(
            prop_id       = self._prop.id if self._prop else None,
            name          = name,
            property_type = self._type_var.get(),
            location      = loc,
            description   = self._desc_var.get(),
        )
        self._on_save(prop)
        self.destroy()


class _UnitDialog(tk.Toplevel):
    def __init__(self, parent, title: str, unit: Unit | None,
                 property_id: int, on_save):
        super().__init__(parent)
        self.title(title)
        self.resizable(False, False)
        self.configure(bg=CARD_BG)
        self.grab_set()
        self._unit        = unit
        self._property_id = property_id
        self._on_save     = on_save
        self._build()
        if unit:
            self._populate(unit)
        self.transient(parent)
        self.wait_window()

    def _build(self):
        f = ttk.Frame(self, style="Card.TFrame", padding=16)
        f.pack(fill="both", expand=True)
        f.columnconfigure(1, weight=1)

        self._num_var    = tk.StringVar()
        self._floor_var  = tk.IntVar(value=1)
        self._size_var   = tk.DoubleVar(value=0)
        self._bed_var    = tk.IntVar(value=1)
        self._bath_var   = tk.IntVar(value=1)
        self._price_var  = tk.DoubleVar(value=0)
        self._status_var = tk.StringVar(value=Unit.STATUSES[0])

        make_form_row(f, "Unit Number *", ttk.Entry, 0, textvariable=self._num_var, width=20)
        make_form_row(f, "Floor",         ttk.Spinbox, 1,
                      textvariable=self._floor_var, from_=1, to=100, width=8)
        make_form_row(f, "Size (sqm)",    ttk.Entry, 2, textvariable=self._size_var, width=20)
        make_form_row(f, "Bedrooms",      ttk.Spinbox, 3,
                      textvariable=self._bed_var, from_=0, to=20, width=8)
        make_form_row(f, "Bathrooms",     ttk.Spinbox, 4,
                      textvariable=self._bath_var, from_=0, to=10, width=8)
        make_form_row(f, "Price ($)",     ttk.Entry, 5, textvariable=self._price_var, width=20)
        make_form_row(f, "Status",        ttk.Combobox, 6,
                      textvariable=self._status_var,
                      values=Unit.STATUSES, state="readonly", width=18)

        btns = ttk.Frame(f, style="Card.TFrame")
        btns.grid(row=7, column=0, columnspan=2, pady=(12, 0))
        ttk.Button(btns, text="Save",   style="Acc.TButton",
                   command=self._submit).pack(side="left", padx=4)
        ttk.Button(btns, text="Cancel", style="Neu.TButton",
                   command=self.destroy).pack(side="left", padx=4)

    def _populate(self, u: Unit):
        self._num_var.set(u.unit_number)
        self._floor_var.set(u.floor)
        self._size_var.set(u.size_sqm)
        self._bed_var.set(u.bedrooms)
        self._bath_var.set(u.bathrooms)
        self._price_var.set(u.price)
        self._status_var.set(u.status)

    def _submit(self):
        num = self._num_var.get().strip()
        if not num:
            messagebox.showerror("Validation", "Unit number is required.", parent=self)
            return
        try:
            price = float(self._price_var.get())
            size  = float(self._size_var.get())
        except ValueError:
            messagebox.showerror("Validation", "Price and Size must be numbers.", parent=self)
            return
        unit = Unit(
            unit_id     = self._unit.id if self._unit else None,
            property_id = self._property_id,
            unit_number = num,
            floor       = int(self._floor_var.get()),
            size_sqm    = size,
            bedrooms    = int(self._bed_var.get()),
            bathrooms   = int(self._bath_var.get()),
            price       = price,
            status      = self._status_var.get(),
        )
        self._on_save(unit)
        self.destroy()