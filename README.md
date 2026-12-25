<div align="center">

<img width="100%" src="https://capsule-render.vercel.app/api?type=waving&color=0:0D1117,50:0E4C48,100:087E63&height=190&section=header&text=Ar%20Raheem%20Healthcare&fontSize=39&fontColor=FFFFFF&fontAlignY=38&animation=fadeIn&desc=Healthcare%20Management%20System&descSize=17&descAlignY=58" />

### Integrated Healthcare Operations. One Platform.

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=22&duration=3000&pause=800&color=10B981&center=true&vCenter=true&width=600&lines=Patient+Management;Lab+%26+Ultrasound+Reports;Pharmacy+%26+Inventory;Billing+%26+Finance" alt="Patient management, diagnostics, pharmacy and billing" />

<br/><br/>

<img src="https://img.shields.io/badge/PYTHON-3776AB?style=for-the-badge&logo=python&logoColor=FFD43B" />
<img src="https://img.shields.io/badge/FLASK-000000?style=for-the-badge&logo=flask&logoColor=white" />
<img src="https://img.shields.io/badge/MYSQL-4479A1?style=for-the-badge&logo=mysql&logoColor=white" />
<img src="https://img.shields.io/badge/JAVASCRIPT-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black" />
<img src="https://img.shields.io/badge/18-Tests_Passed-10B981?style=for-the-badge&labelColor=0D1117" />

<br/><br/>

<a href="#overview"><img src="https://img.shields.io/badge/📖_Overview-0D1117?style=for-the-badge" alt="Overview" /></a>
<a href="#core-features"><img src="https://img.shields.io/badge/✨_Features-0E4C48?style=for-the-badge" alt="Features" /></a>
<a href="#database--architecture"><img src="https://img.shields.io/badge/🗄️_Database-087E63?style=for-the-badge" alt="Database" /></a>
<a href="#installation"><img src="https://img.shields.io/badge/🚀_Install-0E4C48?style=for-the-badge" alt="Installation" /></a>
<a href="#testing"><img src="https://img.shields.io/badge/🧪_Testing-0D1117?style=for-the-badge" alt="Testing" /></a>

</div>

---

## Overview

**Ar Raheem Healthcare Management System** is a web-based application developed for **Ar Raheem Healthcare** to centralize and streamline essential clinic operations.

The system brings together patient registration, appointment scheduling, clinical visits, laboratory and ultrasound services, pharmacy inventory, billing, employee salaries, and expense management.

Built with a **Python Flask backend, MySQL database, and JavaScript-powered frontend**, the application provides an integrated environment for managing day-to-day healthcare administration and operational workflows.

## Application Preview

### 1. Dashboard

<div align="center">

<img src="ScreenShots/dashboard.jfif" width="100%" alt="Ar Raheem Healthcare Dashboard" />

<sub>Centralized dashboard presenting key operational information and activity across the healthcare system.</sub>

</div>

### 2. Application Interface

<div align="center">

<img src="ScreenShots/interface.jfif" width="100%" alt="Ar Raheem Healthcare Application Interface" />

<sub>Application interface showcasing the system's healthcare management workflows.</sub>

</div>

---

## Core Features

### Patient Management
- Patient registration and record management.
- Appointment scheduling.
- Appointment clash detection.
- Clinical visit management.

### Laboratory & Ultrasound
- Laboratory order management.
- Ultrasound order management.
- Specimen tracking.
- Version-controlled diagnostic reports.
- Printable diagnostic results.
- Released reports are preserved; corrections create new report versions.

### Pharmacy Management
- Medicine and inventory management.
- Batch-level stock tracking.
- Expiry-date monitoring.
- Low-stock alerts.
- Pharmacy sales management.

### Billing & Payments
- Bill and invoice management.
- Partial payment support.
- Payment tracking.
- Overpayment protection.

### Financial Management
- Employee salary management.
- Monthly salary records.
- Expense tracking.
- Financial overview.

### Security & Access Control
- Eight application roles.
- Role-based permissions.
- CSRF protection.
- Login lockout protection.
- Audit trail.

---

## Database & Architecture

The application uses a relational **MySQL database** consisting of 24 core tables, alongside role management and audit-trail functionality.

The database supports the system's major operational areas, including patient records, appointments, diagnostic services, pharmacy inventory, billing, and financial management.

### Data Integrity & Consistency

Several database-level and application-level controls help maintain reliable operational records:

- Database constraints enforce one source per bill.
- Duplicate salary records for the same employee and month are prevented.
- Row-level locking protects payment and inventory operations against conflicting concurrent writes.
- Released diagnostic reports are preserved, with corrections recorded as new versions.

### Database Schema

<div align="center">

<img src="ScreenShots/schema-diagram.jfif" width="100%" alt="Database schema of the Ar Raheem Healthcare Management System" />

<sub>Tables, columns and relationships. Click the image to view it larger.</sub>

</div>

---

## Technology Stack

| Category | Technology |
|---|---|
| Backend | Python, Flask |
| Database | MySQL |
| Frontend | JavaScript, HTML, CSS |
| ORM | SQLAlchemy |
| Database Migrations | Flask-Migrate |
| Testing | Pytest |
| Test Database | SQLite |
| Production Database | MySQL |

---

## Installation

### Prerequisites

- Python 3.11 or 3.12
- MySQL 8.0.16 or later
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/shaheer-afridi-ds/clinic-management-system.git
cd clinic-management-system
```

### 2. Create a Virtual Environment

**Windows**

```bash
python -m venv .venv
.venv\Scripts\activate
```

**Linux / macOS**

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

**Windows**

```bash
copy .env.example .env
```

**Linux / macOS**

```bash
cp .env.example .env
```

Configure the required environment variables in `.env`:

```env
SECRET_KEY=your-secret-key
DATABASE_URL=your-mysql-database-url
DEMO_PASSWORD=your-demo-password
```

Use your own secure secret key, database credentials, and administrator password.

### 5. Initialize the Database

Create and configure the MySQL database, then run the database migrations:

```bash
flask --app app:create_app db upgrade
```

### 6. Seed Initial Data

```bash
flask --app app:create_app seed
```

### 7. Run the Application

```bash
flask --app app:create_app run
```

Open the application in your browser:

`http://127.0.0.1:5000`

Sign in using the initial administrator account and the configured `DEMO_PASSWORD`.

---

## Testing

The project includes automated tests covering core application functionality and database behavior.

### Current Test Results

<div align="center">

<img src="https://img.shields.io/badge/SQLite_Tests-18_Passed-087E63?style=for-the-badge&labelColor=0D1117" />
<img src="https://img.shields.io/badge/MySQL_Tests-2_Skipped-0E4C48?style=for-the-badge&labelColor=0D1117" />

</div>

- **18 tests passed** using SQLite.
- **2 MySQL concurrency tests skipped** unless a dedicated MySQL test database is configured.

Run the test suite:

```bash
pytest
```

The skipped MySQL tests require a separately configured MySQL test database.

---

## Development Notes

- The project uses synthetic data for development and testing. It does not contain actual patient records.
- The JavaScript frontend was developed with AI assistance.
- The system has not undergone independent clinical validation or a formal security audit.

---

<div align="center">

<img width="100%" src="https://capsule-render.vercel.app/api?type=waving&color=0:087E63,50:0E4C48,100:0D1117&height=130&section=footer" />

### Ar Raheem Healthcare Management System

**Integrated workflows. Centralized operations. Better organization.**

<sub>Developed for Ar Raheem Healthcare</sub>

</div>
