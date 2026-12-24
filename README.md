<div align="center">

<img width="100%" src="https://capsule-render.vercel.app/api?type=waving&color=0:0D1117,50:3B2F0B,100:FFD43B&height=180&section=header&text=Clinic%20Management%20System&fontSize=44&fontColor=FFFFFF&fontAlignY=35&animation=fadeIn&desc=Patients.%20Diagnostics.%20Pharmacy.%20Billing.&descSize=17&descAlignY=56"/>

![Python](https://img.shields.io/badge/Python-0D1117?style=for-the-badge&logo=python&logoColor=FFD43B)
![Flask](https://img.shields.io/badge/Flask-0D1117?style=for-the-badge&logo=flask&logoColor=FFD43B)
![MySQL](https://img.shields.io/badge/MySQL-0D1117?style=for-the-badge&logo=mysql&logoColor=FFD43B)
![Tests](https://img.shields.io/badge/SQLite_Tests-18_passed-FFD43B?style=for-the-badge&labelColor=0D1117)

</div>

---

## 📖 About

**AURA** is a web app for running a clinic: appointments, visits, lab and ultrasound reports, pharmacy stock, billing, salaries and expenses.

I built it for **Ar Raheem Healthcare** and also submitted it as my Database Systems project at the University of Peshawar.

> All data in this repository is synthetic. It has not been clinically validated or security audited.

---

## ✨ Features

| Area | What it does |
|---|---|
| 🧑‍⚕️ Patients & Appointments | Registration, booking with clash detection, visits |
| 🧪 Lab & Ultrasound | Orders, specimens, versioned reports, printable results |
| 💊 Pharmacy | Batches, expiry and low-stock alerts, sales |
| 💳 Billing | Bills, partial payments, overpayment protection |
| 📊 Finance & Staff | Salaries, expenses, financial overview |
| 🔐 Access Control | 8 roles, CSRF protection, login lockout, audit trail |

---

## 🧠 Database Design

- 24 core tables, plus tables for roles and the audit trail.
- Constraints enforce rules such as one source per bill and one salary per employee per month.
- Row locking guards payments and stock against concurrent writes.
- Released reports are never edited. Corrections create a new version.

[ER Diagram](docs/ER_DIAGRAM.md) · [Data Dictionary](docs/DATA_DICTIONARY.md) · [SQL Schema](docs/schema.sql) · [Permissions](docs/PERMISSIONS.md)

---

## 🚀 Quick Start

You need Python 3.11 or 3.12 and MySQL 8.0.16 or later.

```bash
git clone https://github.com/shaheer-afridi-ds/clinic-management-system.git
cd clinic-management-system
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env           # then set SECRET_KEY and DATABASE_URL
```

Create the MySQL database ([steps here](docs/SETUP.md)), then:

```bash
flask --app app:create_app db upgrade
flask --app app:create_app seed
flask --app app:create_app run
```

Open `http://127.0.0.1:5000` and sign in as `admin` with the `DEMO_PASSWORD` from your `.env`.

---

## ⚠️ Known Limitations

- The 2 MySQL concurrency tests are skipped unless a test database is configured.
- An administrator can enter, verify and release a report alone.
- No refunds, returns or medical image viewer.

---

<div align="center">

### `Design → Build → Improve`

<img width="100%" src="https://capsule-render.vercel.app/api?type=waving&color=0:FFD43B,50:3B2F0B,100:0D1117&height=100&section=footer"/>

</div>
