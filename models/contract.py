"""
models/contract.py - Contract Model
Demonstrates Polymorphism via SaleContract and RentContract subclasses (OOP)
"""
from models.base_model import BaseModel


class Contract(BaseModel):
    """
    Base contract class.  Subclasses add type-specific behaviour
    (polymorphism) – SaleContract and RentContract override label().
    """

    TYPES    = ["Sale", "Rent"]
    STATUSES = ["Active", "Completed", "Cancelled"]

    def __init__(self, unit_id: int, contract_type: str,
                 customer_name: str, customer_phone: str = "",
                 customer_email: str = "", agent_id: int = None,
                 start_date: str = "", end_date: str = "",
                 total_price: float = 0, status: str = "Active",
                 contract_id: int = None, created_at: str = "",
                 unit_info: str = "", agent_name: str = ""):
        self.__id            = contract_id
        self.__unit_id       = unit_id
        self.__unit_info     = unit_info
        self.__agent_id      = agent_id
        self.__agent_name    = agent_name
        self.__contract_type = contract_type
        self.__customer_name  = customer_name
        self.__customer_phone = customer_phone
        self.__customer_email = customer_email
        self.__start_date    = start_date
        self.__end_date      = end_date
        self.__total_price   = total_price
        self.__status        = status
        self.__created_at    = created_at

    # ── Getters ───────────────────────────────────────────────────────────────
    @property
    def id(self): return self.__id

    @property
    def unit_id(self): return self.__unit_id

    @property
    def unit_info(self): return self.__unit_info

    @property
    def agent_id(self): return self.__agent_id

    @property
    def agent_name(self): return self.__agent_name

    @property
    def contract_type(self): return self.__contract_type

    @property
    def customer_name(self): return self.__customer_name

    @property
    def customer_phone(self): return self.__customer_phone

    @property
    def customer_email(self): return self.__customer_email

    @property
    def start_date(self): return self.__start_date

    @property
    def end_date(self): return self.__end_date

    @property
    def total_price(self): return self.__total_price

    @property
    def status(self): return self.__status

    @property
    def created_at(self): return self.__created_at

    # ── Polymorphic label (overridden in subclasses) ───────────────────────────
    def label(self) -> str:
        """Return a human-readable contract label. Polymorphic."""
        return f"Contract [{self.__contract_type}]"

    # ── Abstract implementations ───────────────────────────────────────────────
    def to_dict(self) -> dict:
        return {
            "id": self.__id,
            "unit_id": self.__unit_id,
            "agent_id": self.__agent_id,
            "contract_type": self.__contract_type,
            "customer_name": self.__customer_name,
            "customer_phone": self.__customer_phone,
            "customer_email": self.__customer_email,
            "start_date": self.__start_date,
            "end_date": self.__end_date,
            "total_price": self.__total_price,
            "status": self.__status,
        }

    def __str__(self) -> str:
        return (f"{self.label()}({self.__id}): {self.__customer_name} | "
                f"${self.__total_price:,.0f} | {self.__status}")


# ── Polymorphic subclasses ─────────────────────────────────────────────────────

class SaleContract(Contract):
    """Contract subclass for property sales. Overrides label() – polymorphism."""

    def __init__(self, **kwargs):
        kwargs["contract_type"] = "Sale"
        super().__init__(**kwargs)

    def label(self) -> str:          # Polymorphism: overrides parent
        return "🏠 Sale Contract"


class RentContract(Contract):
    """Contract subclass for rentals. Overrides label() – polymorphism."""

    def __init__(self, **kwargs):
        kwargs["contract_type"] = "Rent"
        super().__init__(**kwargs)

    def label(self) -> str:          # Polymorphism: overrides parent
        return "🔑 Rent Contract"