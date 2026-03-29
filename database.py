"""
database.py - SQLite3 Database Singleton
Property Management System
"""
import sqlite3


class Database:
    """
    Singleton class for managing SQLite3 database connection.
    Ensures only one connection is created throughout the app lifecycle.
    """
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._conn = None
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        """Open connection and create all tables."""
        self._conn = sqlite3.connect("property_mgmt.db", check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys = ON")
        self._create_tables()

    def _create_tables(self):
        """Create all database tables if they don't exist."""
        self._conn.executescript("""
            CREATE TABLE IF NOT EXISTS properties (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                name          TEXT    NOT NULL,
                property_type TEXT    NOT NULL,
                location      TEXT    NOT NULL,
                description   TEXT,
                created_at    DATETIME DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS units (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                property_id INTEGER NOT NULL,
                unit_number TEXT    NOT NULL,
                floor       INTEGER DEFAULT 1,
                size_sqm    REAL    DEFAULT 0,
                bedrooms    INTEGER DEFAULT 1,
                bathrooms   INTEGER DEFAULT 1,
                price       REAL    DEFAULT 0,
                status      TEXT    DEFAULT 'Available',
                FOREIGN KEY (property_id) REFERENCES properties(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS agents (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                name            TEXT    NOT NULL,
                phone           TEXT,
                email           TEXT,
                commission_rate REAL    DEFAULT 3.0,
                hire_date       TEXT,
                is_active       INTEGER DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS contracts (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                unit_id         INTEGER NOT NULL,
                agent_id        INTEGER,
                contract_type   TEXT    NOT NULL,
                customer_name   TEXT    NOT NULL,
                customer_phone  TEXT,
                customer_email  TEXT,
                start_date      TEXT,
                end_date        TEXT,
                total_price     REAL    DEFAULT 0,
                status          TEXT    DEFAULT 'Active',
                created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (unit_id)  REFERENCES units(id),
                FOREIGN KEY (agent_id) REFERENCES agents(id)
            );

            CREATE TABLE IF NOT EXISTS payments (
                id             INTEGER PRIMARY KEY AUTOINCREMENT,
                contract_id    INTEGER NOT NULL,
                amount         REAL    NOT NULL,
                payment_date   TEXT    DEFAULT CURRENT_DATE,
                payment_method TEXT    DEFAULT 'Cash',
                status         TEXT    DEFAULT 'Paid',
                notes          TEXT,
                FOREIGN KEY (contract_id) REFERENCES contracts(id)
            );
        """)
        self._conn.commit()

    # ── CRUD helpers ──────────────────────────────────────────────────────────

    def execute(self, sql: str, params: tuple = ()) -> sqlite3.Cursor:
        cur = self._conn.cursor()
        cur.execute(sql, params)
        self._conn.commit()
        return cur

    def fetchall(self, sql: str, params: tuple = ()) -> list[dict]:
        cur = self._conn.cursor()
        cur.execute(sql, params)
        return [dict(row) for row in cur.fetchall()]

    def fetchone(self, sql: str, params: tuple = ()):
        cur = self._conn.cursor()
        cur.execute(sql, params)
        row = cur.fetchone()
        return dict(row) if row else None

    def close(self):
        if self._conn:
            self._conn.close()