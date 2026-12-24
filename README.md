# Ar Raheem AURA — Healthcare Management System

A local Flask + MySQL academic application for the University of Peshawar Database Systems project. Based on the five-page revised Ar Raheem Healthcare proposal. All **24** listed core entities are present (the request calls them 23 but enumerates 24). No real patient information is included. This is an academic demonstration, not a clinically validated or regulatory-certified system.

**Launch Flask and visit http://127.0.0.1:5000. Do not open a template HTML file directly.** Flask renders the templates, handles sessions and connects them to the database.

## Project layout

```
aura/
  app/
    __init__.py       Application factory and security configuration
    models.py         24 core tables, roles, audit events, SQL constraints
    services.py       Transactional workflows and locking
    integrity.py      ORM immutability guards
    validation.py     Form parsing and field errors
    catalog.py        UI registry and role permission maps
    routes.py         HTTP routes and permission enforcement
    seed.py           Non-destructive, repeatable synthetic seed command
    templates/        Jinja pages and print layouts
    static/           Local CSS and JavaScript, no CDN requirement
  migrations/         Frozen initial Alembic migration
  tests/              Workflow, migration and MySQL concurrency tests
  scripts/            Schema/documentation generator
  docs/               SQL, dictionary, ER diagrams, permissions and demo
  .env.example
  requirements.txt
  docker-compose.yml  Optional local MySQL service
```

## Prerequisites

Python 3.11 or 3.12; MySQL **8.0.16 or later** (8.4 recommended; earlier MySQL 8 releases did not enforce CHECK constraints). MySQL must use InnoDB. Internet access is needed once to install Python packages. Subsequent UI use requires no external fonts or scripts.

Install MySQL Server plus its command-line client using your normal OS installer. Alternatively, install Docker Desktop/Engine, add `MYSQL_ROOT_PASSWORD=<your-local-root-password>` to `.env`, and run `docker compose up -d mysql`. The Docker configuration creates the `aura` database/user; skip the SQL creation step for Docker. Never commit your .env.

## Database creation (native MySQL)

Open `mysql -u root -p` and enter:

```sql
CREATE DATABASE aura CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'aura'@'localhost' IDENTIFIED BY 'aura_local_password';
GRANT ALL PRIVILEGES ON aura.* TO 'aura'@'localhost';
```

The password is a local example. Change it in both MySQL and DATABASE_URL if needed. URL-encode reserved password characters inside DATABASE_URL. For MySQL configured with a different hostname/account matching policy, create the corresponding host-specific user.

## Windows PowerShell

Extract the ZIP, then open PowerShell in its `aura` folder:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
notepad .env
```

Paste the generated value into SECRET_KEY. Confirm DATABASE_URL, set DEMO_MODE=1 and DEMO_PASSWORD=Demo-Aura-2026! for the documented demo credentials. Then:

```powershell
.\.venv\Scripts\python.exe -m flask --app app:create_app db upgrade
.\.venv\Scripts\python.exe -m flask --app app:create_app seed
.\.venv\Scripts\python.exe -m flask --app app:create_app run --host 127.0.0.1 --port 5000
```

Using the venv Python directly avoids PowerShell activation-policy issues. Keep this terminal running. Open **http://127.0.0.1:5000**.

## macOS / Linux

From the extracted `aura` directory:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
.venv/bin/python -c 'import secrets; print(secrets.token_hex(32))'
```

Edit `.env` with your editor; replace SECRET_KEY and confirm the database connection. Then:

```bash
.venv/bin/python -m flask --app app:create_app db upgrade
.venv/bin/python -m flask --app app:create_app seed
.venv/bin/python -m flask --app app:create_app run --host 127.0.0.1 --port 5000
```

Visit **http://127.0.0.1:5000**. Stop with Ctrl+C. Do not expose Flask's development server publicly.

## Demo credentials and dataset

With the example DEMO_PASSWORD, every demonstration account uses **Demo-Aura-2026!**. Usernames: **admin**, reception, doctor, pharmacist, lab, verifier, ultrasound, accountant, staff9, staff10, staff11, staff12. Change DEMO_PASSWORD before the first seed to choose a different password. Changing the variable later does not silently reset existing passwords: use Administration as admin.

Seed data: 40 patients, 6 doctors, 12 employees/accounts, 50 appointments, 35 visits, 25 medicines, 50 batches, 12 posted sales, 10 tests with 20 parameters, 10 lab orders with accepted/rejected specimens, draft/verified/released/amended lab reports, 5 ultrasound orders, 62 bills, full/partial payments, 12 salary payments, 4 paid expenses. Record numbers and quantities are deterministic; dates are relative to the seed day and password hashes use random salts. `seed` skips if accounts exist. It never clears an existing database. Use a separate newly created database when you need a fresh demo.

## Integrity and architecture

- MySQL runs at READ COMMITTED via SQLAlchemy. Each payment locks its bill with SELECT FOR UPDATE before reading SUM(payments). All stock writers lock the batch; sales lock multiple batches in ascending ID order. READ COMMITTED prevents an earlier session/auth read from retaining an outdated aggregate snapshot.
- Services do not commit individually. A route commits the complete operation or rolls back on validation/constraint failure. A pharmacy sale, items, stock deductions and bill share one transaction.
- Unique request tokens make retries idempotent. Sale-item stock reductions are protected by a unique sale_item_id. Stock is always SUM(quantity_change); no editable stock balance column exists.
- Exactly one nullable source FK must be set on a Bill, enforced by CHECK. Each source can be billed only once. Payments must be positive; service logic checks remaining balance under lock.
- Decimal monetary values map to DECIMAL(12,2). PKR is used throughout. Browser totals are previews; server calculations are authoritative.
- All DATETIME values are stored as naive UTC. Display/input converts through Asia/Karachi. DATE fields (birth date, expiry, salary period) are calendar dates, not UTC instants.
- A lab result's parameter must belong to the order's test; an optional specimen must belong to that order and be accepted. Report verification requires every active parameter. Units/reference ranges are copied into result rows. Amendment creates a new draft and copies prior results. Previous released versions remain unchanged. Version 2+ becomes `amended` only on release; it separately passes through draft and verified.
- Financial and stock rows are immutable through the application. Bill voiding is restricted to unpaid bills. Salary month is unique per employee. Expenses are already-paid non-salary costs. No refund, return, accrual accounting, profit reporting or PACS is claimed.
- CSRF protects POSTs. Passwords use Werkzeug's salted hash. Five failed logins lock the account for 15 minutes. Flask-Login session protection is enabled. Set SESSION_COOKIE_SECURE=1 only when serving over HTTPS; keep 0 for local HTTP.
- Report attachments are private, randomized filenames; PDF/PNG/JPEG signatures and a 5 MB limit are checked. Files download as attachments after permission checks. This is basic upload validation, not malware scanning.
- Role and user_roles implement multiple roles per account. AuditEvent gives durable actor/action/entity references. Read docs/PERMISSIONS.md for exact scope.

Do not write directly to tables using a privileged SQL account during the demonstration: cross-record workflow rules reside in transaction services, while SQL enforces foreign keys, arithmetic, uniqueness and local checks. Migration privileges are intentionally broad for local setup; production privilege separation is outside this academic delivery.

## Tests

```bash
python -m pytest -q
```

Use the venv executable instead of `python` if the environment is not activated. By default the tests use disposable SQLite databases for portable application/constraint checks, **not evidence of MySQL locking correctness**.

For MySQL integration, create a disposable database named **aura_test**, grant the test user privileges on it, then set:

```powershell
$env:TEST_DATABASE_URL='mysql+pymysql://aura:aura_local_password@127.0.0.1:3306/aura_test'
.\.venv\Scripts\python.exe -m pytest -q
```

```bash
TEST_DATABASE_URL='mysql+pymysql://aura:aura_local_password@127.0.0.1:3306/aura_test' .venv/bin/python -m pytest -q
```

**The MySQL test fixture drops and recreates tables in aura_test. Never point it at useful data.** A guard rejects other database names. MySQL tests run concurrent payment and sale threads using independent connections.

Also verify the migration on a separate fresh MySQL database with `flask db upgrade` and `flask seed`.

## Backup and restore

Stop application writes while copying files and dumping the database so attachments and SQL refer to the same point in time. Backups contain sensitive data if real data is entered; this demo should use synthetic records only.

Native client, cross-platform (use `--result-file` instead of shell redirection, which avoids PowerShell encoding issues):

```text
mysqldump -u aura -p --single-transaction --no-tablespaces --set-gtid-purged=OFF --default-character-set=utf8mb4 --result-file=aura_backup.sql aura
```

Copy `instance/private_uploads/` (or UPLOAD_FOLDER) alongside the SQL backup. Keep your secret/configuration separately. For a test restore, create `aura_restore` and grant a restore user access. Open MySQL:

```text
mysql -u root -p aura_restore
```

Then at the mysql prompt (use a forward-slash absolute path on Windows):

```sql
SOURCE /absolute/path/aura_backup.sql;
SHOW TABLES;
SELECT COUNT(*) FROM patient;
SELECT COUNT(*) FROM bill;
SELECT SUM(amount) FROM payment;
```

Point a separate app configuration to aura_restore, restore its private_uploads directory, sign in and verify a bill and attachment. Retain the original database until the restore is verified. The dump includes alembic_version; do not re-run the initial migration over already-restored tables. Backup/restore commands were documented, but could not be executed here without MySQL.

## Troubleshooting

- **Access denied / connection refused:** start MySQL, verify host/port, user/password and account host. Confirm the database exists. Docker: `docker compose ps`, then check its logs. Do not substitute a browser URL for DATABASE_URL.
- **Missing configuration:** run from the aura folder and create `.env` from `.env.example`. Both SECRET_KEY and DATABASE_URL are required. A startup error is deliberate when these are absent.
- **Unknown table / missing migration:** run `python -m flask --app app:create_app db upgrade` before seed or login.
- **Login keeps redirecting:** confirm seed ran and use the selected DEMO_PASSWORD; allow cookies; keep SECRET_KEY unchanged between launches. For local HTTP use SESSION_COOKIE_SECURE=0. Five failed attempts require a 15-minute wait.
- **Blank page / “sign in first”:** visit the Flask server at http://127.0.0.1:5000, not a file:// template. Unauthenticated page requests redirect to the actual login page. API calls return JSON 401. Check the Flask terminal if an error page appears.
- **CSRF expired:** reload the form and submit again. Do not disable CSRF as a fix.
- **Port occupied:** add `--port 5001` and open http://127.0.0.1:5001.
- **Invalid selection:** referenced records must exist; inactive medicines/doctors cannot be used in supported workflows.
- **Database rule conflict:** a unique record already exists, salary month is already paid, or the request violates a constraint. No partial transaction is committed.
- **No timezone database on Windows:** install requirements, which include tzdata.

## Included technical documents

- docs/DATA_DICTIONARY.md: every column, type, nullability, key/reference.
- docs/schema.sql: readable MySQL DDL generated from model metadata.
- docs/ER_DIAGRAM.md: Mermaid diagrams covering every declared foreign key.
- docs/PERMISSIONS.md: role matrix and special workflow permissions.
- docs/DEMO.md: connected demonstration script.
