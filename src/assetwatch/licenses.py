from datetime import date

from .db import get_connection
from .models import License, LicenseAssignment


def add_license(db_path: str, name: str, vendor: str, total_seats: int, expiration_date: str = None) -> int:
    """Register a new software license."""
    conn = get_connection(db_path)
    cursor = conn.execute(
        """
        INSERT INTO licenses (name, vendor, total_seats, expiration_date)
        VALUES (?, ?, ?, ?)
        """,
        (name, vendor, total_seats, expiration_date),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id


def list_licenses(db_path: str) -> list[License]:
    """List all registered licenses."""
    conn = get_connection(db_path)
    rows = conn.execute("SELECT * FROM licenses").fetchall()
    conn.close()

    return [
        License(
            id=row["id"],
            name=row["name"],
            vendor=row["vendor"],
            total_seats=row["total_seats"],
            expiration_date=row["expiration_date"],
        )
        for row in rows
    ]


def get_seats_used(db_path: str, license_id: int) -> int:
    """Count how many seats are currently assigned (not yet unassigned)."""
    conn = get_connection(db_path)
    row = conn.execute(
        """
        SELECT COUNT(*) as count FROM license_assignments
        WHERE license_id = ? AND unassigned_date IS NULL
        """,
        (license_id,),
    ).fetchone()
    conn.close()
    return row["count"]


def assign_license(db_path: str, license_id: int, employee_name: str) -> int:
    """Assign a license seat to an employee. Raises if no seats are available."""
    seats_used = get_seats_used(db_path, license_id)

    conn = get_connection(db_path)
    license_row = conn.execute("SELECT total_seats FROM licenses WHERE id = ?", (license_id,)).fetchone()

    if license_row is None:
        conn.close()
        raise ValueError(f"No license found with id {license_id}")

    if seats_used >= license_row["total_seats"]:
        conn.close()
        raise ValueError(f"No available seats for license {license_id} ({seats_used}/{license_row['total_seats']} used)")

    cursor = conn.execute(
        """
        INSERT INTO license_assignments (license_id, employee_name, assigned_date, unassigned_date)
        VALUES (?, ?, ?, NULL)
        """,
        (license_id, employee_name, date.today().isoformat()),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id

def unassign_license(db_path: str, license_id: int, employee_name: str) -> None:
    """Free up a license seat held by an employee."""
    conn = get_connection(db_path)
    conn.execute(
        """
        UPDATE license_assignments
        SET unassigned_date = ?
        WHERE license_id = ? AND employee_name = ? AND unassigned_date IS NULL
        """,
        (date.today().isoformat(), license_id, employee_name),
    )
    conn.commit()
    conn.close()


def get_license_assignments(db_path: str, license_id: int) -> list[LicenseAssignment]:
    """Get all currently-active seat holders for a license."""
    conn = get_connection(db_path)
    rows = conn.execute(
        """
        SELECT * FROM license_assignments
        WHERE license_id = ? AND unassigned_date IS NULL
        """,
        (license_id,),
    ).fetchall()
    conn.close()

    return [
        LicenseAssignment(
            id=row["id"],
            license_id=row["license_id"],
            employee_name=row["employee_name"],
            assigned_date=row["assigned_date"],
            unassigned_date=row["unassigned_date"],
        )
        for row in rows
    ]
