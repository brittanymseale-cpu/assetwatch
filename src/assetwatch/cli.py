import click

from .assets import add_asset, list_assets, get_asset_by_tag, get_expiring_warranties
from .assignments import assign_asset, unassign_asset, get_current_assignment, get_assignment_history, get_assets_for_employee
from .licenses import add_license, list_licenses, get_seats_used, assign_license, unassign_license, get_license_assignments
from .db import init_db
from .web import run_server


DB_PATH = "assets.sqlite"


@click.group()
def cli():
    """assetwatch - track IT assets, assignments, and software licenses."""
    init_db(DB_PATH)


@cli.command()
@click.argument("asset_tag")
@click.argument("asset_type")
@click.argument("name")
@click.argument("serial_number")
@click.argument("purchase_date")
@click.option("--warranty", default=None, help="Warranty expiration date (YYYY-MM-DD).")
def add(asset_tag, asset_type, name, serial_number, purchase_date, warranty):
    """Register a new asset."""
    add_asset(DB_PATH, asset_tag, asset_type, name, serial_number, purchase_date, warranty)
    click.echo(f"Added asset {asset_tag}: {name}")


@cli.command(name="list")
@click.option("--status", default=None, help="Filter by status (available, assigned, retired).")
def list_cmd(status):
    """List all assets."""
    assets = list_assets(DB_PATH, status=status)
    if not assets:
        click.echo("No assets found.")
        return
    for a in assets:
        click.echo(f"{a.asset_tag}  {a.asset_type:10}  {a.name:25}  {a.status:10}  warranty: {a.warranty_expiration}")


@cli.command()
@click.argument("asset_tag")
@click.argument("employee_name")
@click.option("--notes", default="", help="Optional notes about this assignment.")
def assign(asset_tag, employee_name, notes):
    """Assign an asset to an employee."""
    asset = get_asset_by_tag(DB_PATH, asset_tag)
    if asset is None:
        click.echo(f"No asset found with tag {asset_tag}")
        return
    assign_asset(DB_PATH, asset.id, employee_name, notes)
    click.echo(f"Assigned {asset_tag} to {employee_name}")


@cli.command()
@click.argument("asset_tag")
def unassign(asset_tag):
    """Unassign an asset, making it available again."""
    asset = get_asset_by_tag(DB_PATH, asset_tag)
    if asset is None:
        click.echo(f"No asset found with tag {asset_tag}")
        return
    unassign_asset(DB_PATH, asset.id)
    click.echo(f"Unassigned {asset_tag}")


@cli.command()
@click.argument("asset_tag")
def history(asset_tag):
    """Show the full assignment history for an asset."""
    asset = get_asset_by_tag(DB_PATH, asset_tag)
    if asset is None:
        click.echo(f"No asset found with tag {asset_tag}")
        return
    records = get_assignment_history(DB_PATH, asset.id)
    if not records:
        click.echo("No assignment history.")
        return
    for r in records:
        status = "ACTIVE" if r.unassigned_date is None else "ENDED"
        click.echo(f"[{status}] {r.employee_name}  {r.assigned_date} -> {r.unassigned_date or 'present'}")


@cli.command()
@click.option("--within-days", default=30, help="Flag warranties expiring within this many days.")
def expiring(within_days):
    """Show assets with warranties expiring soon."""
    assets = get_expiring_warranties(DB_PATH, within_days=within_days)
    if not assets:
        click.echo("No assets expiring soon.")
        return
    for a in assets:
        click.echo(f"{a.asset_tag}  {a.name}  expires {a.warranty_expiration}")


@cli.command(name="add-license")
@click.argument("name")
@click.argument("vendor")
@click.argument("total_seats", type=int)
@click.option("--expiration", default=None, help="License expiration date (YYYY-MM-DD).")
def add_license_cmd(name, vendor, total_seats, expiration):
    """Register a new software license."""
    license_id = add_license(DB_PATH, name, vendor, total_seats, expiration)
    click.echo(f"Added license '{name}' (id={license_id}) with {total_seats} seats")


@cli.command(name="licenses")
def licenses_cmd():
    """List all licenses with seat usage."""
    licenses = list_licenses(DB_PATH)
    if not licenses:
        click.echo("No licenses found.")
        return
    for lic in licenses:
        used = get_seats_used(DB_PATH, lic.id)
        click.echo(f"[{lic.id}] {lic.name} ({lic.vendor})  {used}/{lic.total_seats} seats used  expires: {lic.expiration_date}")


@cli.command(name="assign-license")
@click.argument("license_id", type=int)
@click.argument("employee_name")
def assign_license_cmd(license_id, employee_name):
    """Assign a license seat to an employee."""
    try:
        assign_license(DB_PATH, license_id, employee_name)
        click.echo(f"Assigned license {license_id} to {employee_name}")
    except ValueError as e:
        click.echo(f"Error: {e}")


@cli.command(name="unassign-license")
@click.argument("license_id", type=int)
@click.argument("employee_name")
def unassign_license_cmd(license_id, employee_name):
    """Free up a license seat held by an employee."""
    unassign_license(DB_PATH, license_id, employee_name)
    click.echo(f"Unassigned license {license_id} from {employee_name}")




@cli.command()
@click.option("--port", default=5000, help="Port to run the web dashboard on.")
def serve(port):
    """Launch the web dashboard."""
    click.echo(f"Starting AssetWatch dashboard at http://127.0.0.1:{port}")
    run_server(port=port)


if __name__ == "__main__":
    cli()
