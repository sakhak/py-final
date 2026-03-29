"""
services/property_service.py - Property & Unit CRUD Services
"""
from services.base_service import BaseService
from models.property import Property, Unit


class PropertyService(BaseService):
    """Service for managing Property records."""

    def get_all(self) -> list[Property]:
        rows = self.db.fetchall("SELECT * FROM properties ORDER BY name")
        return [self._row_to_obj(r) for r in rows]

    def get_by_id(self, record_id: int) -> Property | None:
        row = self.db.fetchone("SELECT * FROM properties WHERE id=?", (record_id,))
        return self._row_to_obj(row) if row else None

    def save(self, prop: Property) -> bool:
        try:
            if prop.id is None:
                self.db.execute(
                    "INSERT INTO properties (name,property_type,location,description) VALUES (?,?,?,?)",
                    (prop.name, prop.property_type, prop.location, prop.description)
                )
            else:
                self.db.execute(
                    "UPDATE properties SET name=?,property_type=?,location=?,description=? WHERE id=?",
                    (prop.name, prop.property_type, prop.location, prop.description, prop.id)
                )
            return True
        except Exception as e:
            print(f"PropertyService.save error: {e}")
            return False

    def delete(self, record_id: int) -> bool:
        try:
            self.db.execute("DELETE FROM properties WHERE id=?", (record_id,))
            return True
        except Exception as e:
            print(f"PropertyService.delete error: {e}")
            return False

    def _row_to_obj(self, row: dict) -> Property:
        return Property(
            prop_id       = row["id"],
            name          = row["name"],
            property_type = row["property_type"],
            location      = row["location"],
            description   = row.get("description", ""),
            created_at    = row.get("created_at", ""),
        )


class UnitService(BaseService):
    """Service for managing Unit records."""

    def get_all(self) -> list[Unit]:
        rows = self.db.fetchall("""
            SELECT u.*, p.name AS property_name
            FROM units u JOIN properties p ON u.property_id = p.id
            ORDER BY p.name, u.unit_number
        """)
        return [self._row_to_obj(r) for r in rows]

    def get_by_property(self, property_id: int) -> list[Unit]:
        rows = self.db.fetchall("""
            SELECT u.*, p.name AS property_name
            FROM units u JOIN properties p ON u.property_id = p.id
            WHERE u.property_id=? ORDER BY u.unit_number
        """, (property_id,))
        return [self._row_to_obj(r) for r in rows]

    def get_available(self) -> list[Unit]:
        rows = self.db.fetchall("""
            SELECT u.*, p.name AS property_name
            FROM units u JOIN properties p ON u.property_id = p.id
            WHERE u.status='Available' ORDER BY p.name, u.unit_number
        """)
        return [self._row_to_obj(r) for r in rows]

    def get_by_id(self, record_id: int) -> Unit | None:
        row = self.db.fetchone("""
            SELECT u.*, p.name AS property_name
            FROM units u JOIN properties p ON u.property_id=p.id
            WHERE u.id=?
        """, (record_id,))
        return self._row_to_obj(row) if row else None

    def save(self, unit: Unit) -> bool:
        try:
            if unit.id is None:
                self.db.execute(
                    """INSERT INTO units
                       (property_id,unit_number,floor,size_sqm,bedrooms,bathrooms,price,status)
                       VALUES (?,?,?,?,?,?,?,?)""",
                    (unit.property_id, unit.unit_number, unit.floor,
                     unit.size_sqm, unit.bedrooms, unit.bathrooms,
                     unit.price, unit.status)
                )
            else:
                self.db.execute(
                    """UPDATE units SET property_id=?,unit_number=?,floor=?,
                       size_sqm=?,bedrooms=?,bathrooms=?,price=?,status=? WHERE id=?""",
                    (unit.property_id, unit.unit_number, unit.floor,
                     unit.size_sqm, unit.bedrooms, unit.bathrooms,
                     unit.price, unit.status, unit.id)
                )
            return True
        except Exception as e:
            print(f"UnitService.save error: {e}")
            return False

    def update_status(self, unit_id: int, status: str) -> bool:
        try:
            self.db.execute("UPDATE units SET status=? WHERE id=?", (status, unit_id))
            return True
        except Exception as e:
            print(f"UnitService.update_status error: {e}")
            return False

    def delete(self, record_id: int) -> bool:
        try:
            self.db.execute("DELETE FROM units WHERE id=?", (record_id,))
            return True
        except Exception as e:
            print(f"UnitService.delete error: {e}")
            return False

    def _row_to_obj(self, row: dict) -> Unit:
        return Unit(
            unit_id       = row["id"],
            property_id   = row["property_id"],
            property_name = row.get("property_name", ""),
            unit_number   = row["unit_number"],
            floor         = row["floor"],
            size_sqm      = row["size_sqm"],
            bedrooms      = row["bedrooms"],
            bathrooms     = row["bathrooms"],
            price         = row["price"],
            status        = row["status"],
        )