"""
models/payment.py - Payment / Financial Transaction Model
"""
from models.base_model import BaseModel


class Payment(BaseModel):
    """Represents a financial payment linked to a contract."""

    METHODS  = ["Cash", "Bank Transfer", "Cheque", "Credit Card", "Online"]
    STATUSES = ["Paid", "Pending", "Overdue"]

    def __init__(self, contract_id: int, amount: float,
                 payment_date: str = "", payment_method: str = "Cash",
                 status: str = "Paid", notes: str = "",
                 payment_id: int = None, contract_info: str = "",
                 customer_name: str = ""):
        self.__id             = payment_id
        self.__contract_id    = contract_id
        self.__contract_info  = contract_info
        self.__customer_name  = customer_name
        self.__amount         = amount
        self.__payment_date   = payment_date
        self.__payment_method = payment_method
        self.__status         = status
        self.__notes          = notes

    # ── Getters ───────────────────────────────────────────────────────────────
    @property
    def id(self): return self.__id

    @property
    def contract_id(self): return self.__contract_id

    @property
    def contract_info(self): return self.__contract_info

    @property
    def customer_name(self): return self.__customer_name

    @property
    def amount(self): return self.__amount

    @property
    def payment_date(self): return self.__payment_date

    @property
    def payment_method(self): return self.__payment_method

    @property
    def status(self): return self.__status

    @property
    def notes(self): return self.__notes

    # ── Setters ───────────────────────────────────────────────────────────────
    @amount.setter
    def amount(self, value: float):
        if value <= 0:
            raise ValueError("Amount must be greater than 0.")
        self.__amount = value

    @status.setter
    def status(self, value: str):
        if value not in self.STATUSES:
            raise ValueError(f"Status must be one of {self.STATUSES}")
        self.__status = value

    # ── Abstract implementations ───────────────────────────────────────────────
    def to_dict(self) -> dict:
        return {
            "id": self.__id,
            "contract_id": self.__contract_id,
            "amount": self.__amount,
            "payment_date": self.__payment_date,
            "payment_method": self.__payment_method,
            "status": self.__status,
            "notes": self.__notes,
        }

    def __str__(self) -> str:
        return (f"Payment({self.__id}): ${self.__amount:,.2f} | "
                f"{self.__payment_date} | {self.__payment_method} | {self.__status}")