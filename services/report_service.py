"""
services/report_service.py - Analytics & Reporting Service
Uses Pandas for data aggregation and analysis (as required by assignment)
"""
import pandas as pd
from database import Database


class ReportService:
    """
    Provides data-analysis reports using Pandas DataFrames.
    Uses Pandas for data aggregation, groupby, and statistical analysis.
    """

    def __init__(self):
        self.db = Database()

    # ── 1. Dashboard Summary ───────────────────────────────────────────────────

    def get_dashboard_summary(self) -> dict:
        """Return high-level KPIs for the dashboard."""
        props    = self.db.fetchone("SELECT COUNT(*) AS c FROM properties")["c"]
        units    = self.db.fetchone("SELECT COUNT(*) AS c FROM units")["c"]
        avail    = self.db.fetchone("SELECT COUNT(*) AS c FROM units WHERE status='Available'")["c"]
        sold     = self.db.fetchone("SELECT COUNT(*) AS c FROM units WHERE status='Sold'")["c"]
        rented   = self.db.fetchone("SELECT COUNT(*) AS c FROM units WHERE status='Rented'")["c"]
        agents   = self.db.fetchone("SELECT COUNT(*) AS c FROM agents WHERE is_active=1")["c"]
        contracts= self.db.fetchone("SELECT COUNT(*) AS c FROM contracts WHERE status='Active'")["c"]
        revenue  = self.db.fetchone(
            "SELECT COALESCE(SUM(amount),0) AS s FROM payments WHERE status='Paid'"
        )["s"]
        return {
            "properties": props,
            "total_units": units,
            "available": avail,
            "sold": sold,
            "rented": rented,
            "active_agents": agents,
            "active_contracts": contracts,
            "total_revenue": revenue,
        }

    # ── 2. Revenue by Month (Pandas groupby) ──────────────────────────────────

    def get_monthly_revenue(self) -> pd.DataFrame:
        """Revenue aggregated by month using Pandas groupby."""
        rows = self.db.fetchall(
            "SELECT payment_date, amount FROM payments WHERE status='Paid'"
        )
        if not rows:
            return pd.DataFrame(columns=["month", "revenue"])
        df = pd.DataFrame(rows)
        df["payment_date"] = pd.to_datetime(df["payment_date"], errors="coerce")
        df = df.dropna(subset=["payment_date"])
        df["month"] = df["payment_date"].dt.to_period("M").astype(str)
        result = df.groupby("month")["amount"].sum().reset_index()
        result.columns = ["month", "revenue"]
        return result.tail(12)   # last 12 months

    # ── 3. Unit Status Distribution (Pandas value_counts) ─────────────────────

    def get_unit_status_distribution(self) -> pd.DataFrame:
        """Count of units by status using Pandas."""
        rows = self.db.fetchall("SELECT status FROM units")
        if not rows:
            return pd.DataFrame(columns=["status", "count"])
        df = pd.DataFrame(rows)
        result = df["status"].value_counts().reset_index()
        result.columns = ["status", "count"]
        return result

    # ── 4. Agent Performance (Pandas merge & agg) ─────────────────────────────

    def get_agent_performance(self) -> pd.DataFrame:
        """Agent sales performance using Pandas merge and aggregation."""
        agents = self.db.fetchall("SELECT id, name, commission_rate FROM agents")
        contracts = self.db.fetchall(
            "SELECT agent_id, total_price, contract_type FROM contracts WHERE status != 'Cancelled'"
        )
        if not agents:
            return pd.DataFrame()
        df_agents    = pd.DataFrame(agents).rename(columns={"id": "agent_id"})
        if contracts:
            df_contracts = pd.DataFrame(contracts)
            agg = df_contracts.groupby("agent_id").agg(
                total_contracts=("total_price", "count"),
                total_revenue=("total_price", "sum")
            ).reset_index()
            df = pd.merge(df_agents, agg, on="agent_id", how="left").fillna(0)
        else:
            df = df_agents.copy()
            df["total_contracts"] = 0
            df["total_revenue"]   = 0
        df["commission_earned"] = df["total_revenue"] * df["commission_rate"] / 100
        df = df.sort_values("total_revenue", ascending=False)
        return df[["name", "total_contracts", "total_revenue", "commission_rate", "commission_earned"]]

    # ── 5. Revenue by Property Type ───────────────────────────────────────────

    def get_revenue_by_type(self) -> pd.DataFrame:
        """Revenue breakdown by property type using Pandas."""
        rows = self.db.fetchall("""
            SELECT p.property_type, SUM(pay.amount) AS revenue
            FROM payments pay
            JOIN contracts c ON pay.contract_id = c.id
            JOIN units u     ON c.unit_id = u.id
            JOIN properties p ON u.property_id = p.id
            WHERE pay.status = 'Paid'
            GROUP BY p.property_type
        """)
        if not rows:
            return pd.DataFrame(columns=["property_type", "revenue"])
        df = pd.DataFrame(rows)
        return df.sort_values("revenue", ascending=False)

    # ── 6. Full Payment Report (Pandas describe) ───────────────────────────────

    def get_payment_statistics(self) -> dict:
        """Descriptive statistics for payments using Pandas describe()."""
        rows = self.db.fetchall("SELECT amount, status, payment_method FROM payments")
        if not rows:
            return {}
        df = pd.DataFrame(rows)
        stats = df["amount"].describe().to_dict()
        by_method = df.groupby("payment_method")["amount"].sum().to_dict()
        by_status = df.groupby("status")["amount"].sum().to_dict()
        return {
            "statistics": stats,
            "by_method":  by_method,
            "by_status":  by_status,
        }