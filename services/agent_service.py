"""
services/agent_service.py - Agent CRUD Service
"""
from services.base_service import BaseService
from models.agent import Agent


class AgentService(BaseService):
    """Service for managing Agent records."""

    def get_all(self) -> list[Agent]:
        rows = self.db.fetchall("SELECT * FROM agents ORDER BY name")
        return [self._row_to_obj(r) for r in rows]

    def get_active(self) -> list[Agent]:
        rows = self.db.fetchall("SELECT * FROM agents WHERE is_active=1 ORDER BY name")
        return [self._row_to_obj(r) for r in rows]

    def get_by_id(self, record_id: int) -> Agent | None:
        row = self.db.fetchone("SELECT * FROM agents WHERE id=?", (record_id,))
        return self._row_to_obj(row) if row else None

    def save(self, agent: Agent) -> bool:
        try:
            if agent.id is None:
                self.db.execute(
                    """INSERT INTO agents
                       (name,phone,email,commission_rate,hire_date,is_active)
                       VALUES (?,?,?,?,?,?)""",
                    (agent.name, agent.phone, agent.email,
                     agent.commission_rate, agent.hire_date,
                     1 if agent.is_active else 0)
                )
            else:
                self.db.execute(
                    """UPDATE agents SET name=?,phone=?,email=?,
                       commission_rate=?,hire_date=?,is_active=? WHERE id=?""",
                    (agent.name, agent.phone, agent.email,
                     agent.commission_rate, agent.hire_date,
                     1 if agent.is_active else 0, agent.id)
                )
            return True
        except Exception as e:
            print(f"AgentService.save error: {e}")
            return False

    def delete(self, record_id: int) -> bool:
        try:
            self.db.execute("DELETE FROM agents WHERE id=?", (record_id,))
            return True
        except Exception as e:
            print(f"AgentService.delete error: {e}")
            return False

    def get_performance(self) -> list[dict]:
        """Return each agent's total contracts and revenue (for analytics)."""
        return self.db.fetchall("""
            SELECT a.name, a.commission_rate,
                   COUNT(c.id) AS total_contracts,
                   COALESCE(SUM(c.total_price),0) AS total_revenue,
                   COALESCE(SUM(c.total_price * a.commission_rate / 100),0) AS commission_earned
            FROM agents a
            LEFT JOIN contracts c ON c.agent_id = a.id AND c.status != 'Cancelled'
            GROUP BY a.id
            ORDER BY total_revenue DESC
        """)

    def _row_to_obj(self, row: dict) -> Agent:
        return Agent(
            agent_id        = row["id"],
            name            = row["name"],
            phone           = row.get("phone", ""),
            email           = row.get("email", ""),
            commission_rate = row["commission_rate"],
            hire_date       = row.get("hire_date", ""),
            is_active       = bool(row["is_active"]),
        )