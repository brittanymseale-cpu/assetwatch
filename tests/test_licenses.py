import pytest

from assetwatch.db import init_db
from assetwatch.licenses import add_license, list_licenses, get_seats_used, assign_license, unassign_license


def test_add_and_list_license(tmp_path):
    db_path = str(tmp_path / "test.sqlite")
    init_db(db_path)

    add_license(db_path, "Microsoft 365 E3", "Microsoft", 2, "2026-12-31")

    licenses = list_licenses(db_path)
    assert len(licenses) == 1
    assert licenses[0].name == "Microsoft 365 E3"
    assert licenses[0].total_seats == 2


def test_assign_license_increments_seats_used(tmp_path):
    db_path = str(tmp_path / "test.sqlite")
    init_db(db_path)
    license_id = add_license(db_path, "Microsoft 365 E3", "Microsoft", 2)

    assign_license(db_path, license_id, "Jane Doe")

    assert get_seats_used(db_path, license_id) == 1


def test_assign_license_raises_when_seats_full(tmp_path):
    db_path = str(tmp_path / "test.sqlite")
    init_db(db_path)
    license_id = add_license(db_path, "Microsoft 365 E3", "Microsoft", 1)
    assign_license(db_path, license_id, "Jane Doe")

    with pytest.raises(ValueError):
        assign_license(db_path, license_id, "John Smith")


def test_unassign_license_frees_seat(tmp_path):
    db_path = str(tmp_path / "test.sqlite")
    init_db(db_path)
    license_id = add_license(db_path, "Microsoft 365 E3", "Microsoft", 1)
    assign_license(db_path, license_id, "Jane Doe")

    unassign_license(db_path, license_id, "Jane Doe")

    assert get_seats_used(db_path, license_id) == 0


def test_assign_license_raises_for_unknown_license(tmp_path):
    db_path = str(tmp_path / "test.sqlite")
    init_db(db_path)

    with pytest.raises(ValueError):
        assign_license(db_path, 999, "Jane Doe")
