"""
services/contract_service.py - Contract CRUD Service
"""
from services.base_service import BaseService
from services.property_service import UnitService
from models.contract import Contract, SaleContract, RentContract


class ContractService(BaseService):
    """Service for managing Contract records."""

    def __init__(self):
        super().__init__()
        self._unit_svc = UnitService()

    def get_all(self) -> list[Contract]:
        rows = self.db.fetchall("""
            SELECT c.*,
                   p.name || ' - Unit ' || u.unit_number AS unit_info,
                   a.name AS agent_name
            FROM contracts c
            JOIN units u ON c.unit_id = u.id
            JOIN properties p ON u.property_id = p.id
            LEFT JOIN agents a ON c.agent_id = a.id
            ORDER BY c.created_at DESC
        """)
        return [self._row_to_obj(r) for r in rows]

    def get_by_id(self, record_id: int) -> Contract | None:
        row = self.db.fetchone("""
            SELECT c.*,
                   p.name || ' - Unit ' || u.unit_number AS unit_info,
                   a.name AS agent_name
            FROM contracts c
            JOIN units u ON c.unit_id = u.id
            JOIN properties p ON u.property_id = p.id
            LEFT JOIN agents a ON c.agent_id = a.id
            WHERE c.id=?
        """, (record_id,))
        return self._row_to_obj(row) if row else None

    def save(self, contract: Contract) -> bool:
        try:
            d = contract.to_dict()
            if contract.id is None:
                self.db.execute(
                    """INSERT INTO contracts
                       (unit_id,agent_id,contract_type,customer_name,customer_phone,
                        customer_email,start_date,end_date,total_price,status)
                       VALUES (?,?,?,?,?,?,?,?,?,?)""",
                    (d["unit_id"], d["agent_id"], d["contract_type"],
                     d["customer_name"], d["customer_phone"], d["customer_email"],
                     d["start_date"], d["end_date"], d["total_price"], d["status"])
                )
                # Update unit status
                new_status = "Sold" if d["contract_type"] == "Sale" else "Rented"
                self._unit_svc.update_status(d["unit_id"], new_status)
            else:
                self.db.execute(
                    """UPDATE contracts SET unit_id=?,agent_id=?,contract_type=?,
                       customer_name=?,customer_phone=?,customer_email=?,
                       start_date=?,end_date=?,total_price=?,status=? WHERE id=?""",
                    (d["unit_id"], d["agent_id"], d["contract_type"],
                     d["customer_name"], d["customer_phone"], d["customer_email"],
                     d["start_date"], d["end_date"], d["total_price"], d["status"],
                     contract.id)
                )
            return True
        except Exception as e:
            print(f"ContractService.save error: {e}")
            return False

    def delete(self, record_id: int) -> bool:
        try:
            # Restore unit to Available
            row = self.db.fetchone("SELECT unit_id FROM contracts WHERE id=?", (record_id,))
            if row:
                self._unit_svc.update_status(row["unit_id"], "Available")
            self.db.execute("DELETE FROM contracts WHERE id=?", (record_id,))
            return True
        except Exception as e:
            print(f"ContractService.delete error: {e}")
            return False

    def _row_to_obj(self, row: dict) -> Contract:
        kwargs = dict(
            contract_id    = row["id"],
            unit_id        = row["unit_id"],
            unit_info      = row.get("unit_info", ""),
            agent_id       = row.get("agent_id"),
            agent_name     = row.get("agent_name", ""),
            contract_type  = row["contract_type"],
            customer_name  = row["customer_name"],
            customer_phone = row.get("customer_phone", ""),
            customer_email = row.get("customer_email", ""),
            start_date     = row.get("start_date", ""),
            end_date       = row.get("end_date", ""),
            total_price    = row["total_price"],
            status         = row["status"],
            created_at     = row.get("created_at", ""),
        )
        if row["contract_type"] == "Sale":
            return SaleContract(**kwargs)
        return RentContract(**kwargs)