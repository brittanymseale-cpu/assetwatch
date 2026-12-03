# assetwatch

A dual-interface tool (CLI + web dashboard) for tracking IT assets, assignments, and software licenses. I was tired of the spread sheets and wanted to make something that is more automated for System admin and It Professionsals.

## Demo

**CLI:**

$ assetwatch add LAPTOP-002 Laptop "MacBook Pro 14" SN99887 2025-01-10 --warranty 2027-01-10
Added asset LAPTOP-002: MacBook Pro 14

$ assetwatch list
LAPTOP-001  Laptop      Dell Latitude 5420         available   warranty: 2025-12-01
MON-001     Monitor     Dell UltraSharp 27         available   warranty: 2026-06-01
LAPTOP-002  Laptop      MacBook Pro 14             available   warranty: 2027-01-10

$ assetwatch assign LAPTOP-002 "Alex Rivera" --notes "Onboarding laptop"
Assigned LAPTOP-002 to Alex Rivera

$ assetwatch history LAPTOP-002
[ACTIVE] Alex Rivera  2026-12-03 -> present

$ assetwatch add-license "Adobe Creative Cloud" Adobe 3 --expiration 2026-12-31
Added license 'Adobe Creative Cloud' (id=2) with 3 seats

$ assetwatch assign-license 1 "Jane Doe"
Error: No available seats for license 1 (2/2 used)

**Web dashboard** (`assetwatch
 (1/3)
serve`): a local browser UI with the full asset table (inline assign/unassign buttons), a form to register new assets, an expiring-warranties checker, and software license seat tracking with over-allocation protection — all in one page.

## Features

- **Asset registry** — track asset tag, type, name, serial number, purchase date, warranty expiration, and lifecycle status (available / assigned / retired)
- **Full assignment history** — every assign/unassign event is preserved with timestamps, not overwritten — answers "who has had this laptop over its lifetime," not just "who has it now"
- **Warranty expiration alerts** — flag any asset whose warranty expires within a configurable number of days
- **Software license seat tracking** — register licenses with a total seat count, assign/unassign seats to employees, and get a hard `ValueError` block if you try to over-allocate beyond available seats
- **Dual interface** — every feature works both as CLI commands and through a Flask-powered web dashboard

## Tech Stack

- **Python 3** — core language
- **Click** — CLI framework
- **Flask + Jinja2** — web dashboard and templating
- **sqlite3** — storage for assets, assignments, licenses, and license assignments, with foreign-key integrity between tables
- **pytest** — automated test suite (15 tests across assets, assignments, and licenses, including the seat-overallocation edge case)
- **Hatchling** — build backend for packaging

## How to Run

bash
Clone
git clone https://github.com/brittanymseale-cpu/assetwatch.git
cd assetwatch

Set up a virtual environment
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate  # Mac/Linux
Install
pip install -e .

CLI usage
assetwatch add <tag> <type> <name> <serial> <purchase-date> --warranty <date>
assetwatch list --status assigned
assetwatch assign <tag> <employee-name> --notes "..."
assetwatch unassign <tag>
assetwatch history <tag>
assetwatch expiring --within-days 30 (2/3)
assetwatch add-license <name> <vendor> <total-seats> --expiration <date>
assetwatch licenses
assetwatch assign-license <license-id> <employee-name>
assetwatch unassign-license <license-id> <employee-name>

Web dashboard
assetwatch serve
then open http://127.0.0.1:5000/

## Running Tests

bash
pytest -v
15 tests covering asset registration and lookup, assignment history and status transitions, and software license seat tracking — including a test that confirms assigning a seat beyond capacity correctly raises an error instead of silently over-allocating.

## Possible Improvements

- CSV export of the full asset inventory for audits
- Bulk import of assets from a spreadsheet
- Email notifications when a warranty is about to expire, instead of requiring a manual check
- Role-based access so only IT admins can modify records, while other staff can view their own assigned assets

## License

MIT — see [LICENSE](LICENSE)