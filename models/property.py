"""
models/property.py - Property & Unit Models
Demonstrates Inheritance: Unit inherits from Property base (OOP)
"""
from models.base_model import BaseModel


class Property(BaseModel):
    """Represents a real-estate property (building / estate)."""

    TYPES = ["Apartment", "Condominium", "Villa", "Commercial", "Land", "House"]

    def __init__(self, name: str, property_type: str, location: str,
                 description: str = "", prop_id: int = None, created_at: str = ""):
        # Encapsulated private attributes
        self.__id = prop_id
        self.__name = name
        self.__property_type = property_type
        self.__location = location
        self.__description = description
        self.__created_at = created_at

    # ── Getters ───────────────────────────────────────────────────────────────
    @property
    def id(self): return self.__id

    @property
    def name(self): return self.__name

    @property
    def property_type(self): return self.__property_type

    @property
    def location(self): return self.__location

    @property
    def description(self): return self.__description

    @property
    def created_at(self): return self.__created_at

    # ── Setters ───────────────────────────────────────────────────────────────
    @name.setter
    def name(self, value: str):
        if not value.strip():
            raise ValueError("Property name cannot be empty.")
        self.__name = value.strip()

    @property_type.setter
    def property_type(self, value: str):
        if value not in self.TYPES:
            raise ValueError(f"Invalid type. Must be one of {self.TYPES}")
        self.__property_type = value

    @location.setter
    def location(self, value: str):
        if not value.strip():
            raise ValueError("Location cannot be empty.")
        self.__location = value.strip()

    @description.setter
    def description(self, value: str):
        self.__description = value

    # ── Abstract implementations ───────────────────────────────────────────────
    def to_dict(self) -> dict:
        return {
            "id": self.__id,
            "name": self.__name,
            "property_type": self.__property_type,
            "location": self.__location,
            "description": self.__description,
        }

    def __str__(self) -> str:
        return f"Property({self.__id}): {self.__name} [{self.__property_type}] @ {self.__location}"


# ── Unit inherits concept from Property context ────────────────────────────────

class Unit(BaseModel):
    """
    Represents a single rentable/sellable unit inside a Property.
    Demonstrates inheritance relationship with Property (child context).
    """

    STATUSES = ["Available", "Sold", "Rented", "Reserved"]

    def __init__(self, property_id: int, unit_number: str, floor: int = 1,
                 size_sqm: float = 0, bedrooms: int = 1, bathrooms: int = 1,
                 price: float = 0, status: str = "Available",
                 unit_id: int = None, property_name: str = ""):
        self.__id = unit_id
        self.__property_id = property_id
        self.__property_name = property_name   # denormalised for display
        self.__unit_number = unit_number
        self.__floor = floor
        self.__size_sqm = size_sqm
        self.__bedrooms = bedrooms
        self.__bathrooms = bathrooms
        self.__price = price
        self.__status = status

    # ── Getters ───────────────────────────────────────────────────────────────
    @property
    def id(self): return self.__id

    @property
    def property_id(self): return self.__property_id

    @property
    def property_name(self): return self.__property_name

    @property
    def unit_number(self): return self.__unit_number

    @property
    def floor(self): return self.__floor

    @property
    def size_sqm(self): return self.__size_sqm

    @property
    def bedrooms(self): return self.__bedrooms

    @property
    def bathrooms(self): return self.__bathrooms

    @property
    def price(self): return self.__price

    @property
    def status(self): return self.__status

    # ── Setters ───────────────────────────────────────────────────────────────
    @price.setter
    def price(self, value: float):
        if value < 0:
            raise ValueError("Price cannot be negative.")
        self.__price = value

    @status.setter
    def status(self, value: str):
        if value not in self.STATUSES:
            raise ValueError(f"Status must be one of {self.STATUSES}")
        self.__status = value

    # ── Abstract implementations ───────────────────────────────────────────────
    def to_dict(self) -> dict:
        return {
            "id": self.__id,
            "property_id": self.__property_id,
            "unit_number": self.__unit_number,
            "floor": self.__floor,
            "size_sqm": self.__size_sqm,
            "bedrooms": self.__bedrooms,
            "bathrooms": self.__bathrooms,
            "price": self.__price,
            "status": self.__status,
        }

    def __str__(self) -> str:
        return (f"Unit({self.__id}): #{self.__unit_number} | "
                f"Floor {self.__floor} | {self.__size_sqm}sqm | ${self.__price:,.0f} | {self.__status}")