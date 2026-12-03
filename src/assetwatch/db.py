import sqlite3
from pathlib import Path


def get_connection(db_path: str) -> sqlite3.Connection:
    """Connect to the database with row access by column name."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(db_path: str) -> None:
    """Create all tables if they don't already exist."""
    conn = get_connection(db_path)

    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS assets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            asset_tag TEXT NOT NULL UNIQUE,
            asset_type TEXT NOT NULL,
            name TEXT NOT NULL,
            serial_number TEXT NOT NULL,
            purchase_date TEXT NOT NULL,
            warranty_expiration TEXT,
            status TEXT NOT NULL DEFAULT 'available'
        )
        """
    )

    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS assignments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            asset_id INTEGER NOT NULL,
            employee_name TEXT NOT NULL,
            assigned_date TEXT NOT NULL,
            unassigned_date TEXT,
            notes TEXT DEFAULT '',
            FOREIGN KEY (asset_id) REFERENCES assets(id)
        )
        """
    )

    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS licenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            vendor TEXT NOT NULL,
            total_seats INTEGER NOT NULL,
            expiration_date TEXT
        )
        """
    )

    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS license_assignments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            license_id INTEGER NOT NULL,
            employee_name TEXT NOT NULL,
            assigned_date TEXT NOT NULL,
            unassigned_date TEXT,
            FOREIGN KEY (license_id) REFERENCES licenses(id)
        )
        """
    )

    conn.commit()
    conn.close()
