"""
models/base_model.py - Abstract Base Model
Demonstrates abstraction and encapsulation (OOP concept)
"""
from abc import ABC, abstractmethod


class BaseModel(ABC):
    """
    Abstract base class for all data models.
    Enforces a common interface via abstract methods.
    """

    @abstractmethod
    def to_dict(self) -> dict:
        """Convert model to dictionary for DB storage."""
        pass

    @abstractmethod
    def __str__(self) -> str:
        """Return human-readable string representation."""
        pass