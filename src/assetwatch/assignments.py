from datetime import date

from .db import get_connection
from .models import Assignment


def assign_asset(db_path: str, asset_id: int, employee_name: str, notes: str = "") -> int:
    """Assign an asset to an employee and mark the asset as assigned."""
    conn = get_connection(db_path)

    cursor = conn.execute(
        """
        INSERT INTO assignments (asset_id, employee_name, assigned_date, unassigned_date, notes)
        VALUES (?, ?, ?, NULL, ?)
        """,
        (asset_id, employee_name, date.today().isoformat(), notes),
    )

    conn.execute("UPDATE assets SET status = 'assigned' WHERE id = ?", (asset_id,))

    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id


def unassign_asset(db_path: str, asset_id: int) -> None:
    """Close out the active assignment for an asset and mark it available."""
    conn = get_connection(db_path)

    conn.execute(
        """
        UPDATE assignments
        SET unassigned_date = ?
        WHERE asset_id = ? AND unassigned_date IS NULL
        """,
        (date.today().isoformat(), asset_id),
    )

    conn.execute("UPDATE assets SET status = 'available' WHERE id = ?", (asset_id,))

    conn.commit()
    conn.close()


def get_current_assignment(db_path: str, asset_id: int) -> Assignment | None:
    """Get the active (not yet unassigned) assignment for an asset, if any."""
    conn = get_connection(db_path)
    row = conn.execute(
        """
        SELECT * FROM assignments
        WHERE asset_id = ? AND unassigned_date IS NULL
        """,
        (asset_id,),
    ).fetchone()
    conn.close()

    if row is None:
        return None

    return Assignment(
        id=row["id"],
        asset_id=row["asset_id"],
        employee_name=row["employee_name"],
        assigned_date=row["assigned_date"],
        unassigned_date=row["unassigned_date"],
        notes=row["notes"],
    )


def get_assignment_history(db_path: str, asset_id: int) -> list[Assignment]:
    """Get the full assignment history for an asset, newest first."""
    conn = get_connection(db_path)
    rows = conn.execute(
        """
        SELECT * FROM assignments
        WHERE asset_id = ?
        ORDER BY id DESC
        """,
        (asset_id,),
    ).fetchall()
    conn.close()

    return [
        Assignment(
            id=row["id"],
            asset_id=row["asset_id"],
            employee_name=row["employee_name"],
            assigned_date=row["assigned_date"],
            unassigned_date=row["unassigned_date"],
            notes=row["notes"],
        )
        for row in rows
    ]

def get_assets_for_employee(db_path: str, employee_name: str) -> list[Assignment]:
    """Get all currently-active assignments for a given employee."""
    conn = get_connection(db_path)
    rows = conn.execute(
        """
        SELECT * FROM assignments
        WHERE employee_name = ? AND unassigned_date IS NULL
        """,
        (employee_name,),
    ).fetchall()
    conn.close()

    return [
        Assignment(
            id=row["id"],
            asset_id=row["asset_id"],
            employee_name=row["employee_name"],
            assigned_date=row["assigned_date"],
            unassigned_date=row["unassigned_date"],
            notes=row["notes"],
        )
        for row in rows
    ]
