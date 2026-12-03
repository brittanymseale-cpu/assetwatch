from dataclasses import dataclass, field
from datetime import date
from typing import Optional


@dataclass
class Asset:
    id: Optional[int]
    asset_tag: str
    asset_type: str
    name: str
    serial_number: str
    purchase_date: str
    warranty_expiration: Optional[str]
    status: str = "available"  # available, assigned, retired


@dataclass
class Assignment:
    id: Optional[int]
    asset_id: int
    employee_name: str
    assigned_date: str
    unassigned_date: Optional[str] = None
    notes: str = ""


@dataclass
class License:
    id: Optional[int]
    name: str
    vendor: str
    total_seats: int
    expiration_date: Optional[str]


@dataclass
class LicenseAssignment:
    id: Optional[int]
    license_id: int
    employee_name: str
    assigned_date: str
    unassigned_date: Optional[str] = None
