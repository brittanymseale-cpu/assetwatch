from assetwatch.db import init_db
from assetwatch.assets import add_asset, list_assets, get_asset_by_tag, update_asset_status, get_expiring_warranties



def test_add_and_list_asset(tmp_path):
    db_path = str(tmp_path / "test.sqlite")
    init_db(db_path)

    add_asset(db_path, "LAPTOP-001", "Laptop", "Dell XPS", "SN001", "2025-01-01", "2027-01-01")

    assets = list_assets(db_path)
    assert len(assets) == 1
    assert assets[0].asset_tag == "LAPTOP-001"
    assert assets[0].status == "available"


def test_list_assets_filters_by_status(tmp_path):
    db_path = str(tmp_path / "test.sqlite")
    init_db(db_path)

    add_asset(db_path, "LAPTOP-001", "Laptop", "Dell XPS", "SN001", "2025-01-01")
    add_asset(db_path, "MON-001", "Monitor", "Dell UltraSharp", "SN002", "2025-01-01")
    update_asset_status(db_path, "MON-001", "retired")

    available = list_assets(db_path, status="available")
    retired = list_assets(db_path, status="retired")

    assert len(available) == 1
    assert len(retired) == 1
    assert available[0].asset_tag == "LAPTOP-001"


def test_get_asset_by_tag_found(tmp_path):
    db_path = str(tmp_path / "test.sqlite")
    init_db(db_path)
    add_asset(db_path, "LAPTOP-001", "Laptop", "Dell XPS", "SN001", "2025-01-01")

    asset = get_asset_by_tag(db_path, "LAPTOP-001")

    assert asset is not None
    assert asset.name == "Dell XPS"


def test_get_asset_by_tag_not_found(tmp_path):
    db_path = str(tmp_path / "test.sqlite")
    init_db(db_path)

    asset = get_asset_by_tag(db_path, "NONEXISTENT")

    assert asset is None


def test_get_expiring_warranties(tmp_path):
    db_path = str(tmp_path / "test.sqlite")
    init_db(db_path)

    add_asset(db_path, "LAPTOP-001", "Laptop", "Dell XPS", "SN001", "2025-01-01", "2020-01-01")
    add_asset(db_path, "LAPTOP-002", "Laptop", "HP EliteBook", "SN002", "2025-01-01", "2099-01-01")

    expiring = get_expiring_warranties(db_path, within_days=30)

    assert len(expiring) == 1
    assert expiring[0].asset_tag == "LAPTOP-001"
