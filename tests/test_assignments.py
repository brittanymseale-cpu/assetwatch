from assetwatch.db import init_db
from assetwatch.assets import add_asset, get_asset_by_tag
from assetwatch.assignments import assign_asset, unassign_asset, get_current_assignment, get_assignment_history, get_assets_for_employee


def test_assign_asset_sets_status(tmp_path):
    db_path = str(tmp_path / "test.sqlite")
    init_db(db_path)
    add_asset(db_path, "LAPTOP-001", "Laptop", "Dell XPS", "SN001", "2025-01-01")
    asset = get_asset_by_tag(db_path, "LAPTOP-001")

    assign_asset(db_path, asset.id, "Jane Doe")

    updated = get_asset_by_tag(db_path, "LAPTOP-001")
    assert updated.status == "assigned"


def test_get_current_assignment(tmp_path):
    db_path = str(tmp_path / "test.sqlite")
    init_db(db_path)
    add_asset(db_path, "LAPTOP-001", "Laptop", "Dell XPS", "SN001", "2025-01-01")
    asset = get_asset_by_tag(db_path, "LAPTOP-001")
    assign_asset(db_path, asset.id, "Jane Doe")

    current = get_current_assignment(db_path, asset.id)

    assert current is not None
    assert current.employee_name == "Jane Doe"
    assert current.unassigned_date is None


def test_unassign_asset_clears_current_assignment(tmp_path):
    db_path = str(tmp_path / "test.sqlite")
    init_db(db_path)
    add_asset(db_path, "LAPTOP-001", "Laptop", "Dell XPS", "SN001", "2025-01-01")
    asset = get_asset_by_tag(db_path, "LAPTOP-001")
    assign_asset(db_path, asset.id, "Jane Doe")

    unassign_asset(db_path, asset.id)

    current = get_current_assignment(db_path, asset.id)
    updated_asset = get_asset_by_tag(db_path, "LAPTOP-001")
    assert current is None
    assert updated_asset.status == "available"


def test_assignment_history_preserved(tmp_path):
    db_path = str(tmp_path / "test.sqlite")
    init_db(db_path)
    add_asset(db_path, "LAPTOP-001", "Laptop", "Dell XPS", "SN001", "2025-01-01")
    asset = get_asset_by_tag(db_path, "LAPTOP-001")
    assign_asset(db_path, asset.id, "Jane Doe")
    unassign_asset(db_path, asset.id)

    history = get_assignment_history(db_path, asset.id)

    assert len(history) == 1
    assert history[0].employee_name == "Jane Doe"
    assert history[0].unassigned_date is not None


def test_get_assets_for_employee(tmp_path):
    db_path = str(tmp_path / "test.sqlite")
    init_db(db_path)
    add_asset(db_path, "LAPTOP-001", "Laptop", "Dell XPS", "SN001", "2025-01-01")
    asset = get_asset_by_tag(db_path, "LAPTOP-001")
    assign_asset(db_path, asset.id, "Jane Doe")

    jane_assets = get_assets_for_employee(db_path, "Jane Doe")

    assert len(jane_assets) == 1
