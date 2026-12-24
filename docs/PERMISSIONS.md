# Roles and permissions

Administrator has all permissions. Roles combine additively through role and user_roles. Server checks guard routes, POST actions, searches, APIs, print views and file retrieval. The assignment is facility-wide, not restricted to a doctor's own patients.

| Entity | Read roles | Create/write roles |
|---|---|---|
| patient | Receptionist, Doctor, Pharmacist, Lab Technician, Diagnostic Verifier, Ultrasound Operator, Accountant | Receptionist |
| doctor | Receptionist, Doctor | Administrator only / workflow managed |
| appointment | Receptionist, Doctor | Receptionist, Doctor |
| visit | Receptionist, Doctor | Receptionist, Doctor |
| medicine | Pharmacist | Pharmacist |
| medicine_batch | Pharmacist | Pharmacist |
| stock_movement | Pharmacist | Pharmacist |
| pharmacy_sale | Pharmacist | Pharmacist |
| lab_test | Doctor, Lab Technician, Diagnostic Verifier | Administrator only / workflow managed |
| lab_test_parameter | Lab Technician, Diagnostic Verifier | Administrator only / workflow managed |
| lab_order | Doctor, Lab Technician, Diagnostic Verifier | Doctor |
| specimen | Lab Technician, Diagnostic Verifier | Lab Technician, Diagnostic Verifier |
| lab_report | Doctor, Lab Technician, Diagnostic Verifier | Lab Technician |
| lab_result | Doctor, Lab Technician, Diagnostic Verifier | Lab Technician |
| ultrasound_type | Doctor, Ultrasound Operator, Diagnostic Verifier | Administrator only / workflow managed |
| ultrasound_order | Doctor, Ultrasound Operator, Diagnostic Verifier | Doctor |
| ultrasound_report | Doctor, Ultrasound Operator, Diagnostic Verifier | Ultrasound Operator |
| bill | Receptionist, Accountant, Pharmacist | Administrator only / workflow managed |
| payment | Receptionist, Accountant | Receptionist, Accountant |
| salary_payment | Accountant | Accountant |
| expense | Accountant | Accountant |
| employee | Accountant | Administrator only / workflow managed |
| user_account | Administrator only | Administrator only / workflow managed |
| audit_event | Administrator only | Administrator only / workflow managed |
| pharmacy_sale_item | Pharmacist | Administrator only / workflow managed |

Special rules: reception can open visits and record fees but cannot edit clinical notes. Only doctors/admin edit clinical visit fields. Technicians/operators prepare reports; Diagnostic Verifier/admin verifies and releases. Lab report amendments require technician/admin; ultrasound amendments require operator/admin. Accountant/admin void unpaid bills and approve payments/expenses; stock approval is administrator-only in the current role map. Issued bills, payments, sales and stock movements cannot be edited through generic forms. Released report prints require read permission. User management and catalogue definitions require Administrator where indicated.

Demo usernames: admin, reception, doctor, pharmacist, lab, verifier, ultrasound, accountant, staff9–staff12. All use the locally configured DEMO_PASSWORD. Additional staff repeat roles to demonstrate multiple employees. A user can have multiple roles.
