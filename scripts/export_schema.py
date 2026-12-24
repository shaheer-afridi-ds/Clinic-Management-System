"""Generate readable MySQL DDL, dictionary and exact FK diagrams from metadata."""
from pathlib import Path
from sqlalchemy.schema import CreateTable,CreateIndex
from sqlalchemy.dialects import mysql
from app.models import db
from app.catalog import ACCESS,WRITE,MODELS,ROLES
out=Path('docs'); out.mkdir(exist_ok=True)
dialect=mysql.dialect()
sql=['-- Ar Raheem AURA. MySQL 8.0.16+ / InnoDB / utf8mb4.\n-- Reference export; use Flask migrations for installation.']
dictionary=['# Data dictionary\n\n24 core tables + role, user_roles and audit_event. Migration tracking adds alembic_version.\n\nAll id columns are surrogate integer primary keys. Unique human-facing record numbers are alternate keys. FK columns use RESTRICT deletion; financial and clinical records have no delete endpoint. Audit actor_id is a user FK; created_by/updated_by are denormalized actor identifiers backed by audit events.\n\nDATETIME values are naive UTC; UI converts to Asia/Karachi. DATE fields are calendar dates. Numeric(12,2) is PKR money. Stock and payment totals are derived, never stored balances.\n']
for table in db.metadata.sorted_tables:
 sql.append(str(CreateTable(table).compile(dialect=dialect))+';')
 for idx in table.indexes: sql.append(str(CreateIndex(idx).compile(dialect=dialect))+';')
 dictionary.append(f'## {table.name}\n\n| Column | Type | Required | Reference / uniqueness |\n|---|---|---|---|')
 for c in table.columns:
  relation=', '.join(str(fk.target_fullname) for fk in c.foreign_keys)
  flags=('Primary key; ' if c.primary_key else '')+('Unique; ' if c.unique else '')+relation
  dictionary.append(f'| {c.name} | {c.type} | {"Yes" if not c.nullable else "No"} | {flags or "—"} |')
 dictionary.append('')
(out/'schema.sql').write_text('\n\n'.join(sql)); (out/'DATA_DICTIONARY.md').write_text('\n'.join(dictionary))
er=['# Relational diagrams\n\nEvery foreign key is listed below, grouped by the referencing table. Optional FKs use zero-or-one parent cardinality. The unique constraints and CHECK expressions are in schema.sql.\n']
for table in db.metadata.sorted_tables:
 fks=list(table.foreign_keys)
 if not fks: continue
 er.append(f'## {table.name}\n\n```mermaid\nerDiagram')
 for fk in fks:
  parent=fk.column.table.name; cardinality='|o' if fk.parent.nullable else '||'
  child='o|' if fk.parent.unique else 'o{'
  er.append(f'    {parent} {cardinality}--{child} {table.name} : "{fk.parent.name}"')
 er.append('```\n')
(out/'ER_DIAGRAM.md').write_text('\n'.join(er))
permissions=['# Roles and permissions\n\nAdministrator has all permissions. Roles combine additively through role and user_roles. Server checks guard routes, POST actions, searches, APIs, print views and file retrieval. The assignment is facility-wide, not restricted to a doctor\'s own patients.\n\n| Entity | Read roles | Create/write roles |\n|---|---|---|']
for entity in MODELS:
 permissions.append(f'| {entity} | {", ".join(ACCESS.get(entity,[])) or "Administrator only"} | {", ".join(WRITE.get(entity,[])) or "Administrator only / workflow managed"} |')
permissions.append('''\nSpecial rules: reception can open visits and record fees but cannot edit clinical notes. Only doctors/admin edit clinical visit fields. Technicians/operators prepare reports; Diagnostic Verifier/admin verifies and releases. Lab report amendments require technician/admin; ultrasound amendments require operator/admin. Accountant/admin void unpaid bills and approve payments/expenses; stock approval is administrator-only in the current role map. Issued bills, payments, sales and stock movements cannot be edited through generic forms. Released report prints require read permission. User management and catalogue definitions require Administrator where indicated.\n\nDemo usernames: admin, reception, doctor, pharmacist, lab, verifier, ultrasound, accountant, staff9–staff12. All use the locally configured DEMO_PASSWORD. Additional staff repeat roles to demonstrate multiple employees. A user can have multiple roles.\n''')
(out/'PERMISSIONS.md').write_text('\n'.join(permissions))
