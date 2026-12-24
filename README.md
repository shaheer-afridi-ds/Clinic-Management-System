\<div align="center">

\<img width="100%" src="[https://capsule-render.vercel.app/api?type=waving&color=0:0D1117,50:0E4C48,100:087E63&height=200&section=header&text=Ar%20Raheem%20Healthcare&fontSize=39&fontColor=FFFFFF&fontAlignY=35&animation=fadeIn&desc=Healthcare%20Management%20System&descSize=18&descAlignY=57](https://capsule-render.vercel.app/api?type=waving\&color=0:0D1117,50:0E4C48,100:087E63\&height=200\&section=header\&text=Ar%20Raheem%20Healthcare\&fontSize=39\&fontColor=FFFFFF\&fontAlignY=35\&animation=fadeIn\&desc=Healthcare%20Management%20System\&descSize=18\&descAlignY=57)" />

\<br/>

### Integrated Healthcare Operations. One Platform.

Patient Management · Diagnostics · Pharmacy · Billing · Finance

\<br/>

\<img src="[https://img.shields.io/badge/Python-0D1117?style=for-the-badge&logo=python&logoColor=55DFB3](https://img.shields.io/badge/Python-0D1117?style=for-the-badge\&logo=python\&logoColor=55DFB3)" />
\<img src="[https://img.shields.io/badge/Flask-0D1117?style=for-the-badge&logo=flask&logoColor=55DFB3](https://img.shields.io/badge/Flask-0D1117?style=for-the-badge\&logo=flask\&logoColor=55DFB3)" />
\<img src="[https://img.shields.io/badge/MySQL-0D1117?style=for-the-badge&logo=mysql&logoColor=55DFB3](https://img.shields.io/badge/MySQL-0D1117?style=for-the-badge\&logo=mysql\&logoColor=55DFB3)" />
\<img src="[https://img.shields.io/badge/JavaScript-0D1117?style=for-the-badge&logo=javascript&logoColor=55DFB3](https://img.shields.io/badge/JavaScript-0D1117?style=for-the-badge\&logo=javascript\&logoColor=55DFB3)" />
\<img src="[https://img.shields.io/badge/Tests-18%20Passed-087E63?style=for-the-badge&labelColor=0D1117](https://img.shields.io/badge/Tests-18%20Passed-087E63?style=for-the-badge\&labelColor=0D1117)" />

\<br/>\<br/>

[Overview](#-overview)   •  
[Features](#-core-features)   •  
[Architecture](#-database--architecture)   •  
[Installation](#-installation)   •  
[Testing](#-testing)

\</div>

---

## 📖 Overview

**Ar Raheem Healthcare Management System** is a web-based application developed for **Ar Raheem Healthcare** to centralize and streamline essential clinic operations.

The platform brings together patient registration, appointment scheduling, clinical visits, laboratory and ultrasound services, pharmacy inventory, billing, employee salaries, and expense management.

Built with a **Python Flask backend, MySQL database, and JavaScript-powered frontend**, the system provides an integrated environment for managing day-to-day healthcare administration and operational workflows.

---

## 🖥️ Application Preview

### 01. Dashboard

\<div align="center">

\<img src="screenshots/dashboard.jfif" width="100%" alt="Ar Raheem Healthcare Management System - Dashboard"/>

\<p>\<sub>Centralized operational dashboard displaying patient activity, appointments, revenue, diagnostic services, pharmacy sales, and departmental performance.\</sub>\</p>

\</div>

### 02. Application Interface

\<div align="center">

\<img src="screenshots/interface.jfif" width="100%" alt="Ar Raheem Healthcare Management System - Application Interface"/>

\<p>\<sub>Application interface showcasing the platform's healthcare management workflows.\</sub>\</p>

\</div>

---

## ✨ Core Features

\<table>
\<tr>
\<td width="50%" valign="top">

### 🧑‍⚕️ Patient Management

- Patient registration and records
- Appointment scheduling
- Appointment clash detection
- Clinical visit management

\</td>
\<td width="50%" valign="top">

### 🧪 Diagnostics

- Laboratory order management
- Ultrasound order management
- Specimen tracking
- Versioned diagnostic reports
- Printable results

\</td>
\</tr>
\<tr>
\<td width="50%" valign="top">

### 💊 Pharmacy

- Medicine inventory
- Batch-level stock tracking
- Expiry-date monitoring
- Low-stock alerts
- Pharmacy sales

\</td>
\<td width="50%" valign="top">

### 💳 Billing & Payments

- Bill and invoice management
- Partial payment support
- Payment tracking
- Overpayment protection

\</td>
\</tr>
\<tr>
\<td width="50%" valign="top">

### 📊 Financial Management

- Employee salary management
- Monthly salary records
- Expense tracking
- Financial overview

\</td> \<td width="50%" valign="top">

### 🔐 Security & Access Control

- Eight application roles
- Role-based permissions
- CSRF protection
- Login lockout protection
- Audit trail

\</td> \</tr> \</table>

---

## 🧠 Database & Architecture

The application uses a relational database structure consisting of **24 core tables**, alongside role and audit-trail functionality.

### Data Integrity

- Database constraints enforce one source per bill.
- Duplicate salary records for the same employee and month are prevented.
- Row-level locking protects payment and inventory operations against conflicting concurrent writes.
- Released diagnostic reports are preserved. Corrections create a new report version rather than modifying the released report.

### Technical Documentation

| Document                                   | Description                    |
| ------------------------------------------ | ------------------------------ |
| [ER Diagram](docs/ER_DIAGRAM.md)           | Database entity relationships  |
| [Data Dictionary](docs/DATA_DICTIONARY.md) | Database tables and fields     |
| [SQL Schema](docs/schema.sql)              | Database schema                |
| [Permissions](docs/PERMISSIONS.md)         | Roles and access permissions   |
| [Setup Guide](docs/SETUP.md)               | Database and application setup |

---

## 🛠️ Technology Stack

\<div align="center">

| Layer               | Technology            |
| :------------------ | :-------------------- |
| Backend             | Python, Flask         |
| Database            | MySQL                 |
| Frontend            | JavaScript, HTML, CSS |
| ORM                 | SQLAlchemy            |
| Database Migrations | Flask-Migrate         |
| Testing             | Pytest                |
| Database Testing    | SQLite, MySQL         |

\</div>

---

## 🚀 Installation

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

Copy the example environment file.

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

### 5. Initialize the Database

Create and configure the MySQL database using the [Setup Guide](docs/SETUP.md).

Run the database migrations:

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

Open the application:

```text
http://127.0.0.1:5000
```

Sign in using the initial administrator account and the configured `DEMO_PASSWORD`.

---

## 🧪 Testing

The project includes automated tests covering core application functionality.

\<div align="center">

\<img src="[https://img.shields.io/badge/SQLite_Tests-18_Passed-087E63?style=for-the-badge&labelColor=0D1117](https://img.shields.io/badge/SQLite_Tests-18_Passed-087E63?style=for-the-badge\&labelColor=0D1117)" />
\<img src="[https://img.shields.io/badge/MySQL_Tests-2_Skipped-0E4C48?style=for-the-badge&labelColor=0D1117](https://img.shields.io/badge/MySQL_Tests-2_Skipped-0E4C48?style=for-the-badge\&labelColor=0D1117)" />

\</div>

- **18 tests passed** using SQLite.
- **2 MySQL concurrency tests skipped** unless a dedicated MySQL test database is configured.

Run the test suite:

```bash
pytest
```

---

## 📌 Development Notes

- All data included in this repository is synthetic and does not represent actual patient records.
- The JavaScript frontend was developed with AI assistance.
- The system has not undergone independent clinical validation or a formal security audit.

---

\<div align="center">

\<img width="100%" src="[https://capsule-render.vercel.app/api?type=waving&color=0:087E63,50:0E4C48,100:0D1117&height=125&section=footer](https://capsule-render.vercel.app/api?type=waving\&color=0:087E63,50:0E4C48,100:0D1117\&height=125\&section=footer)" />

### Ar Raheem Healthcare Management System

**Integrated workflows. Centralized operations. Better organization.**

\<sub>Developed for Ar Raheem Healthcare\</sub>

\<br/>\<br/>

\<img src="[https://img.shields.io/badge/Built%20With-Python%20%7C%20Flask%20%7C%20MySQL-0E4C48?style=flat-square&labelColor=0D1117](https://img.shields.io/badge/Built%20With-Python%20%7C%20Flask%20%7C%20MySQL-0E4C48?style=flat-square\&labelColor=0D1117)" />

\</div>
