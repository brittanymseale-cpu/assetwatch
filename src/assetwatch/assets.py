from datetime import date, datetime, timedelta

from .db import get_connection
from .models import Asset


def add_asset(db_path: str, asset_tag: str, asset_type: str, name: str,
              serial_number: str, purchase_date: str, warranty_expiration: str = None) -> int:
    """Register a new asset. Returns the new asset's id."""
    conn = get_connection(db_path)
    cursor = conn.execute(
        """
        INSERT INTO assets (asset_tag, asset_type, name, serial_number, purchase_date, warranty_expiration, status)
        VALUES (?, ?, ?, ?, ?, ?, 'available')
        """,
        (asset_tag, asset_type, name, serial_number, purchase_date, warranty_expiration),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id


def list_assets(db_path: str, status: str = None) -> list[Asset]:
    """List all assets, optionally filtered by status."""
    conn = get_connection(db_path)

    if status:
        rows = conn.execute("SELECT * FROM assets WHERE status = ?", (status,)).fetchall()
    else:
        rows = conn.execute("SELECT * FROM assets").fetchall()

    conn.close()

    return [
        Asset(
            id=row["id"],
            asset_tag=row["asset_tag"],
            asset_type=row["asset_type"],
            name=row["name"],
            serial_number=row["serial_number"],
            purchase_date=row["purchase_date"],
            warranty_expiration=row["warranty_expiration"],
            status=row["status"],
        )
        for row in rows
    ]


def get_asset_by_tag(db_path: str, asset_tag: str) -> Asset | None:
    """Find a single asset by its tag."""
    conn = get_connection(db_path)
    row = conn.execute("SELECT * FROM assets WHERE asset_tag = ?", (asset_tag,)).fetchone()
    conn.close()

    if row is None:
        return None

    return Asset(
        id=row["id"],
        asset_tag=row["asset_tag"],
        asset_type=row["asset_type"],
        name=row["name"],
        serial_number=row["serial_number"],
        purchase_date=row["purchase_date"],
        warranty_expiration=row["warranty_expiration"],
        status=row["status"],
    )


def update_asset_status(db_path: str, asset_tag: str, new_status: str) -> None:
    """Change an asset's status (available, assigned, retired)."""
    conn = get_connection(db_path)
    conn.execute("UPDATE assets SET status = ? WHERE asset_tag = ?", (new_status, asset_tag))
    conn.commit()
    conn.close()


def get_expiring_warranties(db_path: str, within_days: int = 30) -> list[Asset]:
    """Find assets whose warranty expires within the given number of days."""
    conn = get_connection(db_path)
    rows = conn.execute(
        "SELECT * FROM assets WHERE warranty_expiration IS NOT NULL"
    ).fetchall()
    conn.close()

    cutoff = date.today() + timedelta(days=within_days)
    expiring = []

    for row in rows:
        try:
            expiration = datetime.strptime(row["warranty_expiration"], "%Y-%m-%d").date()
        except (ValueError, TypeError):
            continue

        if expiration <= cutoff:
            expiring.append(
                Asset(
                    id=row["id"],
                    asset_tag=row["asset_tag"],
                    asset_type=row["asset_type"],
                    name=row["name"],
                    serial_number=row["serial_number"],
                    purchase_date=row["purchase_date"],
                    warranty_expiration=row["warranty_expiration"],
                    status=row["status"],
                )
            )

    return expiring
