# Data dictionary

24 core tables + role, user_roles and audit_event. Migration tracking adds alembic_version.

All id columns are surrogate integer primary keys. Unique human-facing record numbers are alternate keys. FK columns use RESTRICT deletion; financial and clinical records have no delete endpoint. Audit actor_id is a user FK; created_by/updated_by are denormalized actor identifiers backed by audit events.

DATETIME values are naive UTC; UI converts to Asia/Karachi. DATE fields are calendar dates. Numeric(12,2) is PKR money. Stock and payment totals are derived, never stored balances.

## doctor

| Column | Type | Required | Reference / uniqueness |
|---|---|---|---|
| full_name | VARCHAR(255) | Yes | — |
| specialty | VARCHAR(255) | No | — |
| qualification | VARCHAR(255) | No | — |
| registration_number | VARCHAR(255) | No | Unique;  |
| phone | VARCHAR(255) | No | — |
| email | VARCHAR(255) | No | — |
| consultation_fee | NUMERIC(12, 2) | Yes | — |
| room_number | VARCHAR(255) | No | — |
| active | BOOLEAN | Yes | — |
| id | INTEGER | Yes | Primary key;  |
| created_at | DATETIME | Yes | — |
| updated_at | DATETIME | Yes | — |
| created_by | INTEGER | No | — |
| updated_by | INTEGER | No | — |

## employee

| Column | Type | Required | Reference / uniqueness |
|---|---|---|---|
| employee_number | VARCHAR(255) | Yes | Unique;  |
| full_name | VARCHAR(255) | Yes | — |
| job_title | VARCHAR(255) | No | — |
| department | VARCHAR(255) | No | — |
| phone | VARCHAR(255) | No | — |
| email | VARCHAR(255) | No | — |
| address | TEXT | No | — |
| emergency_contact | VARCHAR(255) | No | — |
| hire_date | DATE | No | — |
| employment_type | VARCHAR(255) | No | — |
| base_monthly_salary | NUMERIC(12, 2) | Yes | — |
| active | BOOLEAN | Yes | — |
| id | INTEGER | Yes | Primary key;  |
| created_at | DATETIME | Yes | — |
| updated_at | DATETIME | Yes | — |
| created_by | INTEGER | No | — |
| updated_by | INTEGER | No | — |

## lab_test

| Column | Type | Required | Reference / uniqueness |
|---|---|---|---|
| test_code | VARCHAR(255) | Yes | Unique;  |
| test_name | VARCHAR(255) | Yes | — |
| category | VARCHAR(255) | No | — |
| specimen_requirement | VARCHAR(255) | No | — |
| sample_volume | VARCHAR(255) | No | — |
| container_type | VARCHAR(255) | No | — |
| preparation_instructions | TEXT | No | — |
| testing_method | VARCHAR(255) | No | — |
| expected_turnaround_time | VARCHAR(255) | No | — |
| standard_fee | NUMERIC(12, 2) | Yes | — |
| active | BOOLEAN | Yes | — |
| id | INTEGER | Yes | Primary key;  |
| created_at | DATETIME | Yes | — |
| updated_at | DATETIME | Yes | — |
| created_by | INTEGER | No | — |
| updated_by | INTEGER | No | — |

## medicine

| Column | Type | Required | Reference / uniqueness |
|---|---|---|---|
| generic_name | VARCHAR(255) | Yes | — |
| brand_name | VARCHAR(255) | No | — |
| strength | VARCHAR(255) | No | — |
| dosage_form | VARCHAR(255) | No | — |
| stock_unit | VARCHAR(255) | No | — |
| manufacturer | VARCHAR(255) | No | — |
| category | VARCHAR(255) | No | — |
| storage_instructions | TEXT | No | — |
| prescription_required | BOOLEAN | No | — |
| selling_price | NUMERIC(12, 2) | Yes | — |
| reorder_level | INTEGER | No | — |
| active | BOOLEAN | Yes | — |
| id | INTEGER | Yes | Primary key;  |
| created_at | DATETIME | Yes | — |
| updated_at | DATETIME | Yes | — |
| created_by | INTEGER | No | — |
| updated_by | INTEGER | No | — |

## patient

| Column | Type | Required | Reference / uniqueness |
|---|---|---|---|
| mrn | VARCHAR(255) | Yes | Unique;  |
| full_name | VARCHAR(255) | Yes | — |
| date_of_birth | DATE | No | — |
| gender | VARCHAR(255) | No | — |
| phone | VARCHAR(255) | No | — |
| email | VARCHAR(255) | No | — |
| address | TEXT | No | — |
| emergency_contact_name | VARCHAR(255) | No | — |
| emergency_contact_phone | VARCHAR(255) | No | — |
| registration_date | DATETIME | No | — |
| active | BOOLEAN | Yes | — |
| id | INTEGER | Yes | Primary key;  |
| created_at | DATETIME | Yes | — |
| updated_at | DATETIME | Yes | — |
| created_by | INTEGER | No | — |
| updated_by | INTEGER | No | — |

## role

| Column | Type | Required | Reference / uniqueness |
|---|---|---|---|
| name | VARCHAR(255) | Yes | Unique;  |
| id | INTEGER | Yes | Primary key;  |
| created_at | DATETIME | Yes | — |
| updated_at | DATETIME | Yes | — |
| created_by | INTEGER | No | — |
| updated_by | INTEGER | No | — |

## ultrasound_type

| Column | Type | Required | Reference / uniqueness |
|---|---|---|---|
| scan_code | VARCHAR(255) | Yes | Unique;  |
| scan_name | VARCHAR(255) | Yes | — |
| body_region | VARCHAR(255) | No | — |
| preparation_instructions | TEXT | No | — |
| expected_duration | INTEGER | No | — |
| standard_fee | NUMERIC(12, 2) | Yes | — |
| active | BOOLEAN | Yes | — |
| id | INTEGER | Yes | Primary key;  |
| created_at | DATETIME | Yes | — |
| updated_at | DATETIME | Yes | — |
| created_by | INTEGER | No | — |
| updated_by | INTEGER | No | — |

## lab_test_parameter

| Column | Type | Required | Reference / uniqueness |
|---|---|---|---|
| lab_test_id | INTEGER | Yes | lab_test.id |
| parameter_name | VARCHAR(255) | Yes | — |
| result_type | VARCHAR(255) | No | — |
| unit | VARCHAR(255) | No | — |
| display_order | INTEGER | No | — |
| active | BOOLEAN | Yes | — |
| id | INTEGER | Yes | Primary key;  |
| created_at | DATETIME | Yes | — |
| updated_at | DATETIME | Yes | — |
| created_by | INTEGER | No | — |
| updated_by | INTEGER | No | — |

## medicine_batch

| Column | Type | Required | Reference / uniqueness |
|---|---|---|---|
| medicine_id | INTEGER | Yes | medicine.id |
| batch_number | VARCHAR(255) | Yes | — |
| manufacturing_date | DATE | No | — |
| expiry_date | DATE | Yes | — |
| supplier_name | VARCHAR(255) | No | — |
| supplier_contact | VARCHAR(255) | No | — |
| purchase_invoice_number | VARCHAR(255) | No | — |
| received_date | DATE | No | — |
| storage_location | VARCHAR(255) | No | — |
| id | INTEGER | Yes | Primary key;  |
| created_at | DATETIME | Yes | — |
| updated_at | DATETIME | Yes | — |
| created_by | INTEGER | No | — |
| updated_by | INTEGER | No | — |

## pharmacy_sale

| Column | Type | Required | Reference / uniqueness |
|---|---|---|---|
| receipt_number | VARCHAR(255) | Yes | Unique;  |
| patient_id | INTEGER | No | patient.id |
| sale_date | DATETIME | No | — |
| status | VARCHAR(255) | Yes | — |
| posted_at | DATETIME | No | — |
| notes | TEXT | No | — |
| request_key | VARCHAR(255) | Yes | Unique;  |
| id | INTEGER | Yes | Primary key;  |
| created_at | DATETIME | Yes | — |
| updated_at | DATETIME | Yes | — |
| created_by | INTEGER | No | — |
| updated_by | INTEGER | No | — |

## user_account

| Column | Type | Required | Reference / uniqueness |
|---|---|---|---|
| employee_id | INTEGER | Yes | Unique; employee.id |
| username | VARCHAR(255) | Yes | Unique;  |
| password_hash | VARCHAR(255) | Yes | — |
| active | BOOLEAN | Yes | — |
| last_login | DATETIME | No | — |
| failed_login_count | INTEGER | Yes | — |
| locked_until | DATETIME | No | — |
| password_changed_at | DATETIME | No | — |
| deactivated_at | DATETIME | No | — |
| id | INTEGER | Yes | Primary key;  |
| created_at | DATETIME | Yes | — |
| updated_at | DATETIME | Yes | — |
| created_by | INTEGER | No | — |
| updated_by | INTEGER | No | — |

## appointment

| Column | Type | Required | Reference / uniqueness |
|---|---|---|---|
| booking_number | VARCHAR(255) | Yes | Unique;  |
| patient_id | INTEGER | Yes | patient.id |
| doctor_id | INTEGER | Yes | doctor.id |
| booking_date | DATETIME | No | — |
| scheduled_start | DATETIME | Yes | — |
| scheduled_end | DATETIME | Yes | — |
| appointment_type | VARCHAR(255) | No | — |
| reason | TEXT | No | — |
| priority | VARCHAR(255) | No | — |
| status | VARCHAR(255) | Yes | — |
| cancellation_reason | VARCHAR(255) | No | — |
| booked_by | INTEGER | No | user_account.id |
| check_in_time | DATETIME | No | — |
| id | INTEGER | Yes | Primary key;  |
| created_at | DATETIME | Yes | — |
| updated_at | DATETIME | Yes | — |
| created_by | INTEGER | No | — |
| updated_by | INTEGER | No | — |

## audit_event

| Column | Type | Required | Reference / uniqueness |
|---|---|---|---|
| actor_id | INTEGER | No | user_account.id |
| action | VARCHAR(255) | Yes | — |
| entity | VARCHAR(255) | Yes | — |
| record_id | INTEGER | Yes | — |
| id | INTEGER | Yes | Primary key;  |
| created_at | DATETIME | Yes | — |
| updated_at | DATETIME | Yes | — |
| created_by | INTEGER | No | — |
| updated_by | INTEGER | No | — |

## expense

| Column | Type | Required | Reference / uniqueness |
|---|---|---|---|
| expense_date | DATE | Yes | — |
| category | VARCHAR(255) | Yes | — |
| description | TEXT | Yes | — |
| payee_name | VARCHAR(255) | No | — |
| payee_contact | VARCHAR(255) | No | — |
| amount | NUMERIC(12, 2) | Yes | — |
| currency | VARCHAR(3) | No | — |
| method | VARCHAR(255) | Yes | — |
| invoice_number | VARCHAR(255) | No | — |
| receipt_file | VARCHAR(255) | No | — |
| cost_centre | VARCHAR(255) | No | — |
| recorded_by | INTEGER | No | user_account.id |
| approved_by | INTEGER | No | user_account.id |
| notes | TEXT | No | — |
| id | INTEGER | Yes | Primary key;  |
| created_at | DATETIME | Yes | — |
| updated_at | DATETIME | Yes | — |
| created_by | INTEGER | No | — |
| updated_by | INTEGER | No | — |

## pharmacy_sale_item

| Column | Type | Required | Reference / uniqueness |
|---|---|---|---|
| sale_id | INTEGER | Yes | pharmacy_sale.id |
| batch_id | INTEGER | Yes | medicine_batch.id |
| quantity | INTEGER | Yes | — |
| unit_selling_price | NUMERIC(12, 2) | Yes | — |
| discount_amount | NUMERIC(12, 2) | Yes | — |
| tax_amount | NUMERIC(12, 2) | Yes | — |
| id | INTEGER | Yes | Primary key;  |
| created_at | DATETIME | Yes | — |
| updated_at | DATETIME | Yes | — |
| created_by | INTEGER | No | — |
| updated_by | INTEGER | No | — |

## salary_payment

| Column | Type | Required | Reference / uniqueness |
|---|---|---|---|
| employee_id | INTEGER | Yes | employee.id |
| salary_month | VARCHAR(7) | Yes | — |
| period_start | DATE | Yes | — |
| period_end | DATE | Yes | — |
| base_amount | NUMERIC(12, 2) | Yes | — |
| allowances | NUMERIC(12, 2) | Yes | — |
| overtime_amount | NUMERIC(12, 2) | Yes | — |
| deductions | NUMERIC(12, 2) | Yes | — |
| payment_date | DATETIME | No | — |
| method | VARCHAR(255) | Yes | — |
| reference | VARCHAR(255) | No | — |
| recorded_by | INTEGER | No | user_account.id |
| approved_by | INTEGER | No | user_account.id |
| id | INTEGER | Yes | Primary key;  |
| created_at | DATETIME | Yes | — |
| updated_at | DATETIME | Yes | — |
| created_by | INTEGER | No | — |
| updated_by | INTEGER | No | — |

## user_roles

| Column | Type | Required | Reference / uniqueness |
|---|---|---|---|
| user_id | INTEGER | Yes | Primary key; user_account.id |
| role_id | INTEGER | Yes | Primary key; role.id |

## stock_movement

| Column | Type | Required | Reference / uniqueness |
|---|---|---|---|
| batch_id | INTEGER | Yes | medicine_batch.id |
| sale_item_id | INTEGER | No | Unique; pharmacy_sale_item.id |
| occurred_at | DATETIME | No | — |
| movement_type | VARCHAR(255) | Yes | — |
| quantity_change | INTEGER | Yes | — |
| unit_purchase_cost | NUMERIC(12, 2) | No | — |
| reason | VARCHAR(255) | Yes | — |
| reference_number | VARCHAR(255) | No | — |
| recorded_by | INTEGER | No | user_account.id |
| approved_by | INTEGER | No | user_account.id |
| id | INTEGER | Yes | Primary key;  |
| created_at | DATETIME | Yes | — |
| updated_at | DATETIME | Yes | — |
| created_by | INTEGER | No | — |
| updated_by | INTEGER | No | — |

## visit

| Column | Type | Required | Reference / uniqueness |
|---|---|---|---|
| patient_id | INTEGER | Yes | patient.id |
| doctor_id | INTEGER | Yes | doctor.id |
| appointment_id | INTEGER | No | Unique; appointment.id |
| visit_date | DATETIME | No | — |
| symptoms | TEXT | No | — |
| diagnosis | TEXT | No | — |
| clinical_notes | TEXT | No | — |
| temperature | NUMERIC(5, 2) | No | — |
| blood_pressure | VARCHAR(255) | No | — |
| pulse | INTEGER | No | — |
| weight | NUMERIC(6, 2) | No | — |
| consultation_fee | NUMERIC(12, 2) | Yes | — |
| follow_up_date | DATE | No | — |
| status | VARCHAR(255) | Yes | — |
| id | INTEGER | Yes | Primary key;  |
| created_at | DATETIME | Yes | — |
| updated_at | DATETIME | Yes | — |
| created_by | INTEGER | No | — |
| updated_by | INTEGER | No | — |

## lab_order

| Column | Type | Required | Reference / uniqueness |
|---|---|---|---|
| order_number | VARCHAR(255) | Yes | Unique;  |
| visit_id | INTEGER | Yes | visit.id |
| lab_test_id | INTEGER | Yes | lab_test.id |
| requesting_doctor_id | INTEGER | Yes | doctor.id |
| request_date | DATETIME | No | — |
| priority | VARCHAR(255) | No | — |
| clinical_notes | TEXT | No | — |
| charged_fee | NUMERIC(12, 2) | Yes | — |
| assigned_technician | INTEGER | No | user_account.id |
| status | VARCHAR(255) | Yes | — |
| cancellation_reason | VARCHAR(255) | No | — |
| completion_date | DATETIME | No | — |
| id | INTEGER | Yes | Primary key;  |
| created_at | DATETIME | Yes | — |
| updated_at | DATETIME | Yes | — |
| created_by | INTEGER | No | — |
| updated_by | INTEGER | No | — |

## ultrasound_order

| Column | Type | Required | Reference / uniqueness |
|---|---|---|---|
| order_number | VARCHAR(255) | Yes | Unique;  |
| visit_id | INTEGER | Yes | visit.id |
| ultrasound_type_id | INTEGER | Yes | ultrasound_type.id |
| requesting_doctor_id | INTEGER | Yes | doctor.id |
| request_date | DATETIME | No | — |
| priority | VARCHAR(255) | No | — |
| clinical_indication | TEXT | No | — |
| scheduled_time | DATETIME | No | — |
| assigned_operator | INTEGER | No | user_account.id |
| charged_fee | NUMERIC(12, 2) | Yes | — |
| status | VARCHAR(255) | Yes | — |
| cancellation_reason | VARCHAR(255) | No | — |
| completion_date | DATETIME | No | — |
| id | INTEGER | Yes | Primary key;  |
| created_at | DATETIME | Yes | — |
| updated_at | DATETIME | Yes | — |
| created_by | INTEGER | No | — |
| updated_by | INTEGER | No | — |

## bill

| Column | Type | Required | Reference / uniqueness |
|---|---|---|---|
| bill_number | VARCHAR(255) | Yes | Unique;  |
| visit_id | INTEGER | No | Unique; visit.id |
| sale_id | INTEGER | No | Unique; pharmacy_sale.id |
| lab_order_id | INTEGER | No | Unique; lab_order.id |
| ultrasound_order_id | INTEGER | No | Unique; ultrasound_order.id |
| issue_date | DATETIME | No | — |
| due_date | DATE | No | — |
| subtotal | NUMERIC(12, 2) | Yes | — |
| discount_amount | NUMERIC(12, 2) | Yes | — |
| tax_amount | NUMERIC(12, 2) | Yes | — |
| final_amount | NUMERIC(12, 2) | Yes | — |
| currency | VARCHAR(3) | Yes | — |
| status | VARCHAR(255) | Yes | — |
| issued_by | INTEGER | No | user_account.id |
| void_reason | VARCHAR(255) | No | — |
| id | INTEGER | Yes | Primary key;  |
| created_at | DATETIME | Yes | — |
| updated_at | DATETIME | Yes | — |
| created_by | INTEGER | No | — |
| updated_by | INTEGER | No | — |

## lab_report

| Column | Type | Required | Reference / uniqueness |
|---|---|---|---|
| lab_order_id | INTEGER | Yes | lab_order.id |
| report_number | VARCHAR(255) | Yes | Unique;  |
| version_number | INTEGER | Yes | — |
| result_summary | TEXT | No | — |
| interpretation | TEXT | No | — |
| report_file | VARCHAR(255) | No | — |
| status | VARCHAR(255) | Yes | — |
| prepared_by | INTEGER | No | user_account.id |
| prepared_at | DATETIME | No | — |
| verified_by | INTEGER | No | user_account.id |
| verified_at | DATETIME | No | — |
| released_at | DATETIME | No | — |
| amendment_reason | VARCHAR(255) | No | — |
| id | INTEGER | Yes | Primary key;  |
| created_at | DATETIME | Yes | — |
| updated_at | DATETIME | Yes | — |
| created_by | INTEGER | No | — |
| updated_by | INTEGER | No | — |

## specimen

| Column | Type | Required | Reference / uniqueness |
|---|---|---|---|
| lab_order_id | INTEGER | Yes | lab_order.id |
| barcode | VARCHAR(255) | Yes | Unique;  |
| specimen_type | VARCHAR(255) | No | — |
| collection_site | VARCHAR(255) | No | — |
| container | VARCHAR(255) | No | — |
| volume | VARCHAR(255) | No | — |
| collected_at | DATETIME | No | — |
| collected_by | INTEGER | No | user_account.id |
| received_at | DATETIME | No | — |
| received_by | INTEGER | No | user_account.id |
| condition | VARCHAR(255) | No | — |
| storage_location | VARCHAR(255) | No | — |
| status | VARCHAR(255) | Yes | — |
| rejection_reason | VARCHAR(255) | No | — |
| disposal_date | DATE | No | — |
| id | INTEGER | Yes | Primary key;  |
| created_at | DATETIME | Yes | — |
| updated_at | DATETIME | Yes | — |
| created_by | INTEGER | No | — |
| updated_by | INTEGER | No | — |

## ultrasound_report

| Column | Type | Required | Reference / uniqueness |
|---|---|---|---|
| ultrasound_order_id | INTEGER | Yes | ultrasound_order.id |
| report_number | VARCHAR(255) | Yes | Unique;  |
| version_number | INTEGER | Yes | — |
| scan_date | DATETIME | No | — |
| operator | INTEGER | No | user_account.id |
| findings | TEXT | No | — |
| measurements_summary | TEXT | No | — |
| impression | TEXT | No | — |
| study_link | VARCHAR(255) | No | — |
| report_file | VARCHAR(255) | No | — |
| prepared_by | INTEGER | No | user_account.id |
| verified_by | INTEGER | No | user_account.id |
| verified_at | DATETIME | No | — |
| released_at | DATETIME | No | — |
| status | VARCHAR(255) | Yes | — |
| amendment_reason | VARCHAR(255) | No | — |
| id | INTEGER | Yes | Primary key;  |
| created_at | DATETIME | Yes | — |
| updated_at | DATETIME | Yes | — |
| created_by | INTEGER | No | — |
| updated_by | INTEGER | No | — |

## lab_result

| Column | Type | Required | Reference / uniqueness |
|---|---|---|---|
| report_id | INTEGER | Yes | lab_report.id |
| parameter_id | INTEGER | Yes | lab_test_parameter.id |
| specimen_id | INTEGER | No | specimen.id |
| numeric_result | NUMERIC(16, 5) | No | — |
| text_result | TEXT | No | — |
| unit | VARCHAR(255) | No | — |
| reference_range | VARCHAR(255) | No | — |
| abnormal_flag | VARCHAR(255) | No | — |
| critical_flag | BOOLEAN | No | — |
| testing_method | VARCHAR(255) | No | — |
| analyser_identifier | VARCHAR(255) | No | — |
| tested_by | INTEGER | No | user_account.id |
| tested_at | DATETIME | No | — |
| id | INTEGER | Yes | Primary key;  |
| created_at | DATETIME | Yes | — |
| updated_at | DATETIME | Yes | — |
| created_by | INTEGER | No | — |
| updated_by | INTEGER | No | — |

## payment

| Column | Type | Required | Reference / uniqueness |
|---|---|---|---|
| bill_id | INTEGER | Yes | bill.id |
| receipt_number | VARCHAR(255) | Yes | Unique;  |
| payment_date | DATETIME | No | — |
| amount | NUMERIC(12, 2) | Yes | — |
| method | VARCHAR(255) | Yes | — |
| transaction_reference | VARCHAR(255) | No | — |
| received_by | INTEGER | No | user_account.id |
| notes | TEXT | No | — |
| request_key | VARCHAR(255) | Yes | Unique;  |
| id | INTEGER | Yes | Primary key;  |
| created_at | DATETIME | Yes | — |
| updated_at | DATETIME | Yes | — |
| created_by | INTEGER | No | — |
| updated_by | INTEGER | No | — |
