"""
services/financial_service.py - Payment / Financial CRUD Service
"""
from services.base_service import BaseService
from models.payment import Payment


class FinancialService(BaseService):
    """Service for managing Payment (financial transaction) records."""

    def get_all(self) -> list[Payment]:
        rows = self.db.fetchall("""
            SELECT p.*,
                   c.customer_name,
                   c.contract_type || ' #' || c.id AS contract_info
            FROM payments p
            JOIN contracts c ON p.contract_id = c.id
            ORDER BY p.payment_date DESC, p.id DESC
        """)
        return [self._row_to_obj(r) for r in rows]

    def get_by_id(self, record_id: int) -> Payment | None:
        row = self.db.fetchone("""
            SELECT p.*,
                   c.customer_name,
                   c.contract_type || ' #' || c.id AS contract_info
            FROM payments p
            JOIN contracts c ON p.contract_id = c.id
            WHERE p.id=?
        """, (record_id,))
        return self._row_to_obj(row) if row else None

    def get_by_contract(self, contract_id: int) -> list[Payment]:
        rows = self.db.fetchall("""
            SELECT p.*,
                   c.customer_name,
                   c.contract_type || ' #' || c.id AS contract_info
            FROM payments p
            JOIN contracts c ON p.contract_id = c.id
            WHERE p.contract_id=? ORDER BY p.payment_date
        """, (contract_id,))
        return [self._row_to_obj(r) for r in rows]

    def save(self, payment: Payment) -> bool:
        try:
            d = payment.to_dict()
            if payment.id is None:
                self.db.execute(
                    """INSERT INTO payments
                       (contract_id,amount,payment_date,payment_method,status,notes)
                       VALUES (?,?,?,?,?,?)""",
                    (d["contract_id"], d["amount"], d["payment_date"],
                     d["payment_method"], d["status"], d["notes"])
                )
            else:
                self.db.execute(
                    """UPDATE payments SET contract_id=?,amount=?,payment_date=?,
                       payment_method=?,status=?,notes=? WHERE id=?""",
                    (d["contract_id"], d["amount"], d["payment_date"],
                     d["payment_method"], d["status"], d["notes"], payment.id)
                )
            return True
        except Exception as e:
            print(f"FinancialService.save error: {e}")
            return False

    def delete(self, record_id: int) -> bool:
        try:
            self.db.execute("DELETE FROM payments WHERE id=?", (record_id,))
            return True
        except Exception as e:
            print(f"FinancialService.delete error: {e}")
            return False

    def get_summary(self) -> dict:
        """Return aggregate financial KPIs."""
        row = self.db.fetchone("""
            SELECT
                COUNT(*) AS total_payments,
                COALESCE(SUM(CASE WHEN status='Paid'    THEN amount ELSE 0 END),0) AS total_paid,
                COALESCE(SUM(CASE WHEN status='Pending' THEN amount ELSE 0 END),0) AS total_pending,
                COALESCE(SUM(CASE WHEN status='Overdue' THEN amount ELSE 0 END),0) AS total_overdue
            FROM payments
        """)
        return row or {}

    def _row_to_obj(self, row: dict) -> Payment:
        return Payment(
            payment_id     = row["id"],
            contract_id    = row["contract_id"],
            contract_info  = row.get("contract_info", ""),
            customer_name  = row.get("customer_name", ""),
            amount         = row["amount"],
            payment_date   = row.get("payment_date", ""),
            payment_method = row.get("payment_method", "Cash"),
            status         = row.get("status", "Paid"),
            notes          = row.get("notes", ""),
        )