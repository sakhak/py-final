"""
services/base_service.py - Abstract Base Service
Demonstrates abstraction at the service layer (OOP).
All concrete services must implement get_all, get_by_id, save, delete.
"""
from abc import ABC, abstractmethod
from database import Database


class BaseService(ABC):
    """
    Abstract base class for all service/repository classes.
    Provides shared DB access and enforces CRUD interface.
    """

    def __init__(self):
        self.db = Database()   # Singleton DB instance

    @abstractmethod
    def get_all(self) -> list:
        """Return all records as model instances."""
        pass

    @abstractmethod
    def get_by_id(self, record_id: int):
        """Return a single record by primary key."""
        pass

    @abstractmethod
    def save(self, model) -> bool:
        """Insert (new) or update (existing) a model instance."""
        pass

    @abstractmethod
    def delete(self, record_id: int) -> bool:
        """Delete a record by primary key."""
        pass