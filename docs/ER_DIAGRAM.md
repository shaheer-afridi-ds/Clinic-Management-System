# Relational diagrams

Every foreign key is listed below, grouped by the referencing table. Optional FKs use zero-or-one parent cardinality. The unique constraints and CHECK expressions are in schema.sql.

## lab_test_parameter

```mermaid
erDiagram
    lab_test ||--o{ lab_test_parameter : "lab_test_id"
```

## medicine_batch

```mermaid
erDiagram
    medicine ||--o{ medicine_batch : "medicine_id"
```

## pharmacy_sale

```mermaid
erDiagram
    patient |o--o{ pharmacy_sale : "patient_id"
```

## user_account

```mermaid
erDiagram
    employee ||--o| user_account : "employee_id"
```

## appointment

```mermaid
erDiagram
    patient ||--o{ appointment : "patient_id"
    doctor ||--o{ appointment : "doctor_id"
    user_account |o--o{ appointment : "booked_by"
```

## audit_event

```mermaid
erDiagram
    user_account |o--o{ audit_event : "actor_id"
```

## expense

```mermaid
erDiagram
    user_account |o--o{ expense : "recorded_by"
    user_account |o--o{ expense : "approved_by"
```

## pharmacy_sale_item

```mermaid
erDiagram
    medicine_batch ||--o{ pharmacy_sale_item : "batch_id"
    pharmacy_sale ||--o{ pharmacy_sale_item : "sale_id"
```

## salary_payment

```mermaid
erDiagram
    user_account |o--o{ salary_payment : "approved_by"
    employee ||--o{ salary_payment : "employee_id"
    user_account |o--o{ salary_payment : "recorded_by"
```

## user_roles

```mermaid
erDiagram
    user_account ||--o{ user_roles : "user_id"
    role ||--o{ user_roles : "role_id"
```

## stock_movement

```mermaid
erDiagram
    user_account |o--o{ stock_movement : "recorded_by"
    user_account |o--o{ stock_movement : "approved_by"
    medicine_batch ||--o{ stock_movement : "batch_id"
    pharmacy_sale_item |o--o| stock_movement : "sale_item_id"
```

## visit

```mermaid
erDiagram
    appointment |o--o| visit : "appointment_id"
    patient ||--o{ visit : "patient_id"
    doctor ||--o{ visit : "doctor_id"
```

## lab_order

```mermaid
erDiagram
    user_account |o--o{ lab_order : "assigned_technician"
    doctor ||--o{ lab_order : "requesting_doctor_id"
    lab_test ||--o{ lab_order : "lab_test_id"
    visit ||--o{ lab_order : "visit_id"
```

## ultrasound_order

```mermaid
erDiagram
    user_account |o--o{ ultrasound_order : "assigned_operator"
    doctor ||--o{ ultrasound_order : "requesting_doctor_id"
    ultrasound_type ||--o{ ultrasound_order : "ultrasound_type_id"
    visit ||--o{ ultrasound_order : "visit_id"
```

## bill

```mermaid
erDiagram
    ultrasound_order |o--o| bill : "ultrasound_order_id"
    user_account |o--o{ bill : "issued_by"
    pharmacy_sale |o--o| bill : "sale_id"
    visit |o--o| bill : "visit_id"
    lab_order |o--o| bill : "lab_order_id"
```

## lab_report

```mermaid
erDiagram
    user_account |o--o{ lab_report : "prepared_by"
    lab_order ||--o{ lab_report : "lab_order_id"
    user_account |o--o{ lab_report : "verified_by"
```

## specimen

```mermaid
erDiagram
    user_account |o--o{ specimen : "received_by"
    user_account |o--o{ specimen : "collected_by"
    lab_order ||--o{ specimen : "lab_order_id"
```

## ultrasound_report

```mermaid
erDiagram
    user_account |o--o{ ultrasound_report : "verified_by"
    ultrasound_order ||--o{ ultrasound_report : "ultrasound_order_id"
    user_account |o--o{ ultrasound_report : "operator"
    user_account |o--o{ ultrasound_report : "prepared_by"
```

## lab_result

```mermaid
erDiagram
    lab_test_parameter ||--o{ lab_result : "parameter_id"
    specimen |o--o{ lab_result : "specimen_id"
    user_account |o--o{ lab_result : "tested_by"
    lab_report ||--o{ lab_result : "report_id"
```

## payment

```mermaid
erDiagram
    user_account |o--o{ payment : "received_by"
    bill ||--o{ payment : "bill_id"
```
