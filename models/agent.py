"""
models/agent.py - Sales Agent Model
"""
from models.base_model import BaseModel


class Agent(BaseModel):
    """Represents a real-estate sales agent."""

    def __init__(self, name: str, phone: str = "", email: str = "",
                 commission_rate: float = 3.0, hire_date: str = "",
                 is_active: bool = True, agent_id: int = None):
        self.__id = agent_id
        self.__name = name
        self.__phone = phone
        self.__email = email
        self.__commission_rate = commission_rate
        self.__hire_date = hire_date
        self.__is_active = is_active

    # ── Getters ───────────────────────────────────────────────────────────────
    @property
    def id(self): return self.__id

    @property
    def name(self): return self.__name

    @property
    def phone(self): return self.__phone

    @property
    def email(self): return self.__email

    @property
    def commission_rate(self): return self.__commission_rate

    @property
    def hire_date(self): return self.__hire_date

    @property
    def is_active(self): return self.__is_active

    # ── Setters ───────────────────────────────────────────────────────────────
    @name.setter
    def name(self, value: str):
        if not value.strip():
            raise ValueError("Agent name cannot be empty.")
        self.__name = value.strip()

    @commission_rate.setter
    def commission_rate(self, value: float):
        if not (0 <= value <= 100):
            raise ValueError("Commission rate must be 0–100%.")
        self.__commission_rate = value

    @is_active.setter
    def is_active(self, value: bool):
        self.__is_active = value

    # ── Abstract implementations ───────────────────────────────────────────────
    def to_dict(self) -> dict:
        return {
            "id": self.__id,
            "name": self.__name,
            "phone": self.__phone,
            "email": self.__email,
            "commission_rate": self.__commission_rate,
            "hire_date": self.__hire_date,
            "is_active": 1 if self.__is_active else 0,
        }

    def __str__(self) -> str:
        status = "Active" if self.__is_active else "Inactive"
        return f"Agent({self.__id}): {self.__name} | {self.__commission_rate}% | {status}"