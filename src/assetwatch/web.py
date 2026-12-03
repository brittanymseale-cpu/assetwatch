import os

from flask import Flask, render_template, request

from .assets import add_asset, list_assets, get_asset_by_tag, get_expiring_warranties
from .assignments import assign_asset, unassign_asset
from .licenses import add_license, list_licenses, get_seats_used

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static"),
)

DB_PATH = "assets.sqlite"


def _licenses_with_usage():
    licenses = list_licenses(DB_PATH)
    result = []
    for lic in licenses:
        result.append({
            "name": lic.name,
            "vendor": lic.vendor,
            "total_seats": lic.total_seats,
            "expiration_date": lic.expiration_date,
            "seats_used": get_seats_used(DB_PATH, lic.id),
        })
    return result


@app.route("/")
def index():
    assets = list_assets(DB_PATH)
    licenses = _licenses_with_usage()
    return render_template(
        "index.html", 
        assets=assets, 
        licenses=licenses)


@app.route("/add-asset", methods=["POST"])
def add_asset_route():
    add_asset(
        DB_PATH,
        request.form["asset_tag"],
        request.form["asset_type"],
        request.form["name"],
        request.form["serial_number"],
        request.form["purchase_date"],
        request.form.get("warranty_expiration") or None,
    )
    assets = list_assets(DB_PATH)
    licenses = _licenses_with_usage()
    return render_template(
        "index.html",
        assets=assets,
        licenses=licenses,
        message=f"Added asset {request.form['asset_tag']}",
    )


@app.route("/assign", methods=["POST"])
def assign_route():
    asset_tag = request.form["asset_tag"]
    employee_name = request.form["employee_name"]
    asset = get_asset_by_tag(DB_PATH, asset_tag)
    if asset:
        assign_asset(DB_PATH, asset.id, employee_name)

    assets = list_assets(DB_PATH)
    licenses = _licenses_with_usage()
    return render_template(
        "index.html",
        assets=assets,
        licenses=licenses,
        message=f"Assigned {asset_tag} to {employee_name}",
    )


@app.route("/unassign", methods=["POST"])
def unassign_route():
    asset_tag = request.form["asset_tag"]
    asset = get_asset_by_tag(DB_PATH, asset_tag)
    if asset:
        unassign_asset(DB_PATH, asset.id)

    assets = list_assets(DB_PATH)
    licenses = _licenses_with_usage()
    return render_template(
"index.html",
        assets=assets,
        licenses=licenses,
        message=f"Unassigned {asset_tag}",
    )


@app.route("/expiring", methods=["GET"])
def expiring_route():
    within_days = int(request.args.get("within_days", 30))
    expiring_assets = get_expiring_warranties(DB_PATH, within_days=within_days)

    assets = list_assets(DB_PATH)
    licenses = _licenses_with_usage()
    return render_template(
        "index.html",
        assets=assets,
        licenses=licenses,
        expiring_assets=expiring_assets,
    )


@app.route("/add-license", methods=["POST"])
def add_license_route():
    add_license(
        DB_PATH,
        request.form["name"],
        request.form["vendor"],
        int(request.form["total_seats"]),
        request.form.get("expiration") or None,
    )

    assets = list_assets(DB_PATH)
    licenses = _licenses_with_usage()
    return render_template(
        "index.html",
        assets=assets,
        licenses=licenses,
        message=f"Added license {request.form['name']}",
    )


def run_server(host="127.0.0.1", port=5000, debug=False):
    app.run(host=host, port=port, debug=debug)
