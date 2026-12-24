"""Explicit relational schema. Amounts use DECIMAL; naive datetimes are UTC."""
from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from sqlalchemy import CheckConstraint, UniqueConstraint

db = SQLAlchemy()
def utcnow(): return datetime.now(timezone.utc).replace(tzinfo=None)
def localday():
    from zoneinfo import ZoneInfo
    return datetime.now(ZoneInfo('Asia/Karachi')).date()
def C(kind=db.String(255), *args, **kw): return db.Column(kind, *args, **kw)
def FK(table, **kw): return C(db.Integer, db.ForeignKey(table+'.id', ondelete='RESTRICT'), **kw)
def money(**kw): return C(db.Numeric(12,2), default=0, **kw)
class Record:
    id = C(db.Integer, primary_key=True)
    created_at = C(db.DateTime, default=utcnow, nullable=False)
    updated_at = C(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)
    created_by = C(db.Integer)
    updated_by = C(db.Integer)
    __table_args__ = {'mysql_engine':'InnoDB','mysql_charset':'utf8mb4'}
class Patient(Record,db.Model):
    mrn=C(unique=True,nullable=False); full_name=C(nullable=False,index=True); date_of_birth=C(db.Date); gender=C(); phone=C(); email=C(); address=C(db.Text); emergency_contact_name=C(); emergency_contact_phone=C(); registration_date=C(db.DateTime,default=utcnow); active=C(db.Boolean,default=True,nullable=False)
class Doctor(Record,db.Model):
    full_name=C(nullable=False); specialty=C(); qualification=C(); registration_number=C(unique=True); phone=C(); email=C(); consultation_fee=money(nullable=False); room_number=C(); active=C(db.Boolean,default=True,nullable=False)
class Employee(Record,db.Model):
    employee_number=C(unique=True,nullable=False); full_name=C(nullable=False); job_title=C(); department=C(); phone=C(); email=C(); address=C(db.Text); emergency_contact=C(); hire_date=C(db.Date); employment_type=C(); base_monthly_salary=money(nullable=False); active=C(db.Boolean,default=True,nullable=False)
user_roles=db.Table('user_roles',C(db.Integer,db.ForeignKey('user_account.id',ondelete='RESTRICT'),name='user_id',primary_key=True),C(db.Integer,db.ForeignKey('role.id',ondelete='RESTRICT'),name='role_id',primary_key=True))
class Role(Record,db.Model):
    name=C(unique=True,nullable=False)
class UserAccount(UserMixin,Record,db.Model):
    employee_id=FK('employee',nullable=False,unique=True); username=C(unique=True,nullable=False); password_hash=C(nullable=False); active=C(db.Boolean,default=True,nullable=False); last_login=C(db.DateTime); failed_login_count=C(db.Integer,default=0,nullable=False); locked_until=C(db.DateTime); password_changed_at=C(db.DateTime); deactivated_at=C(db.DateTime)
    roles=db.relationship(Role,secondary=user_roles,lazy='selectin')
    @property
    def is_active(self): return self.active
class Appointment(Record,db.Model):
    booking_number=C(unique=True,nullable=False); patient_id=FK('patient',nullable=False); doctor_id=FK('doctor',nullable=False,index=True); booking_date=C(db.DateTime,default=utcnow); scheduled_start=C(db.DateTime,nullable=False,index=True); scheduled_end=C(db.DateTime,nullable=False); appointment_type=C(); reason=C(db.Text); priority=C(default='routine'); status=C(default='scheduled',nullable=False); cancellation_reason=C(); booked_by=FK('user_account'); check_in_time=C(db.DateTime)
    __table_args__=(CheckConstraint('scheduled_end > scheduled_start',name='appointment_duration'),Record.__table_args__)
class Visit(Record,db.Model):
    patient_id=FK('patient',nullable=False); doctor_id=FK('doctor',nullable=False); appointment_id=FK('appointment',unique=True); visit_date=C(db.DateTime,default=utcnow); symptoms=C(db.Text); diagnosis=C(db.Text); clinical_notes=C(db.Text); temperature=C(db.Numeric(5,2)); blood_pressure=C(); pulse=C(db.Integer); weight=C(db.Numeric(6,2)); consultation_fee=money(nullable=False); follow_up_date=C(db.Date); status=C(default='active',nullable=False)
class Medicine(Record,db.Model):
    generic_name=C(nullable=False); brand_name=C(); strength=C(); dosage_form=C(); stock_unit=C(); manufacturer=C(); category=C(); storage_instructions=C(db.Text); prescription_required=C(db.Boolean,default=False); selling_price=money(nullable=False); reorder_level=C(db.Integer,default=10); active=C(db.Boolean,default=True,nullable=False)
class MedicineBatch(Record,db.Model):
    medicine_id=FK('medicine',nullable=False); batch_number=C(nullable=False); manufacturing_date=C(db.Date); expiry_date=C(db.Date,nullable=False,index=True); supplier_name=C(); supplier_contact=C(); purchase_invoice_number=C(); received_date=C(db.Date); storage_location=C()
    __table_args__=(UniqueConstraint('medicine_id','batch_number',name='batch_identity'),Record.__table_args__)
class PharmacySale(Record,db.Model):
    receipt_number=C(unique=True,nullable=False); patient_id=FK('patient'); sale_date=C(db.DateTime,default=utcnow); status=C(default='draft',nullable=False); posted_at=C(db.DateTime); notes=C(db.Text); request_key=C(unique=True,nullable=False)
class PharmacySaleItem(Record,db.Model):
    sale_id=FK('pharmacy_sale',nullable=False); batch_id=FK('medicine_batch',nullable=False); quantity=C(db.Integer,nullable=False); unit_selling_price=money(nullable=False); discount_amount=money(nullable=False); tax_amount=money(nullable=False)
    __table_args__=(CheckConstraint('quantity > 0 AND unit_selling_price >= 0 AND discount_amount >= 0 AND tax_amount >= 0 AND quantity * unit_selling_price >= discount_amount',name='valid_sale_item'),Record.__table_args__)
    @property
    def line_total(self): return self.quantity*self.unit_selling_price-self.discount_amount+self.tax_amount
class StockMovement(Record,db.Model):
    batch_id=FK('medicine_batch',nullable=False); sale_item_id=FK('pharmacy_sale_item',unique=True); occurred_at=C(db.DateTime,default=utcnow); movement_type=C(nullable=False); quantity_change=C(db.Integer,nullable=False); unit_purchase_cost=money(); reason=C(nullable=False); reference_number=C(); recorded_by=FK('user_account'); approved_by=FK('user_account')
    __table_args__=(CheckConstraint('quantity_change <> 0',name='nonzero_movement'),Record.__table_args__)
class LabTest(Record,db.Model):
    test_code=C(unique=True,nullable=False); test_name=C(nullable=False); category=C(); specimen_requirement=C(); sample_volume=C(); container_type=C(); preparation_instructions=C(db.Text); testing_method=C(); expected_turnaround_time=C(); standard_fee=money(nullable=False); active=C(db.Boolean,default=True,nullable=False)
class LabTestParameter(Record,db.Model):
    lab_test_id=FK('lab_test',nullable=False); parameter_name=C(nullable=False); result_type=C(default='numeric'); unit=C(); display_order=C(db.Integer,default=0); active=C(db.Boolean,default=True,nullable=False)
class LabOrder(Record,db.Model):
    order_number=C(unique=True,nullable=False); visit_id=FK('visit',nullable=False); lab_test_id=FK('lab_test',nullable=False); requesting_doctor_id=FK('doctor',nullable=False); request_date=C(db.DateTime,default=utcnow); priority=C(default='routine'); clinical_notes=C(db.Text); charged_fee=money(nullable=False); assigned_technician=FK('user_account'); status=C(default='requested',nullable=False); cancellation_reason=C(); completion_date=C(db.DateTime)
class Specimen(Record,db.Model):
    lab_order_id=FK('lab_order',nullable=False); barcode=C(unique=True,nullable=False); specimen_type=C(); collection_site=C(); container=C(); volume=C(); collected_at=C(db.DateTime); collected_by=FK('user_account'); received_at=C(db.DateTime); received_by=FK('user_account'); condition=C(); storage_location=C(); status=C(default='pending',nullable=False); rejection_reason=C(); disposal_date=C(db.Date)
class LabReport(Record,db.Model):
    lab_order_id=FK('lab_order',nullable=False); report_number=C(unique=True,nullable=False); version_number=C(db.Integer,nullable=False); result_summary=C(db.Text); interpretation=C(db.Text); report_file=C(); status=C(default='draft',nullable=False); prepared_by=FK('user_account'); prepared_at=C(db.DateTime,default=utcnow); verified_by=FK('user_account'); verified_at=C(db.DateTime); released_at=C(db.DateTime); amendment_reason=C()
    __table_args__=(UniqueConstraint('lab_order_id','version_number',name='lab_version'),Record.__table_args__)
class LabResult(Record,db.Model):
    report_id=FK('lab_report',nullable=False); parameter_id=FK('lab_test_parameter',nullable=False); specimen_id=FK('specimen'); numeric_result=C(db.Numeric(16,5)); text_result=C(db.Text); unit=C(); reference_range=C(); abnormal_flag=C(); critical_flag=C(db.Boolean,default=False); testing_method=C(); analyser_identifier=C(); tested_by=FK('user_account'); tested_at=C(db.DateTime,default=utcnow)
    __table_args__=(UniqueConstraint('report_id','parameter_id',name='result_parameter'),CheckConstraint('(numeric_result IS NOT NULL) <> (text_result IS NOT NULL)',name='one_result_value'),Record.__table_args__)
class UltrasoundType(Record,db.Model):
    scan_code=C(unique=True,nullable=False); scan_name=C(nullable=False); body_region=C(); preparation_instructions=C(db.Text); expected_duration=C(db.Integer); standard_fee=money(nullable=False); active=C(db.Boolean,default=True,nullable=False)
class UltrasoundOrder(Record,db.Model):
    order_number=C(unique=True,nullable=False); visit_id=FK('visit',nullable=False); ultrasound_type_id=FK('ultrasound_type',nullable=False); requesting_doctor_id=FK('doctor',nullable=False); request_date=C(db.DateTime,default=utcnow); priority=C(default='routine'); clinical_indication=C(db.Text); scheduled_time=C(db.DateTime); assigned_operator=FK('user_account'); charged_fee=money(nullable=False); status=C(default='requested',nullable=False); cancellation_reason=C(); completion_date=C(db.DateTime)
class UltrasoundReport(Record,db.Model):
    ultrasound_order_id=FK('ultrasound_order',nullable=False); report_number=C(unique=True,nullable=False); version_number=C(db.Integer,nullable=False); scan_date=C(db.DateTime); operator=FK('user_account'); findings=C(db.Text); measurements_summary=C(db.Text); impression=C(db.Text); study_link=C(); report_file=C(); prepared_by=FK('user_account'); verified_by=FK('user_account'); verified_at=C(db.DateTime); released_at=C(db.DateTime); status=C(default='draft',nullable=False); amendment_reason=C()
    __table_args__=(UniqueConstraint('ultrasound_order_id','version_number',name='ultrasound_version'),Record.__table_args__)
class Bill(Record,db.Model):
    bill_number=C(unique=True,nullable=False); visit_id=FK('visit',unique=True); sale_id=FK('pharmacy_sale',unique=True); lab_order_id=FK('lab_order',unique=True); ultrasound_order_id=FK('ultrasound_order',unique=True); issue_date=C(db.DateTime,default=utcnow); due_date=C(db.Date); subtotal=money(nullable=False); discount_amount=money(nullable=False); tax_amount=money(nullable=False); final_amount=money(nullable=False); currency=C(db.String(3),default='PKR',nullable=False); status=C(default='issued',nullable=False); issued_by=FK('user_account'); void_reason=C()
    __table_args__=(CheckConstraint('(CASE WHEN visit_id IS NULL THEN 0 ELSE 1 END + CASE WHEN sale_id IS NULL THEN 0 ELSE 1 END + CASE WHEN lab_order_id IS NULL THEN 0 ELSE 1 END + CASE WHEN ultrasound_order_id IS NULL THEN 0 ELSE 1 END) = 1',name='exactly_one_source'),CheckConstraint('subtotal >= 0 AND discount_amount >= 0 AND tax_amount >= 0 AND final_amount >= 0 AND final_amount = subtotal - discount_amount + tax_amount',name='bill_arithmetic'),Record.__table_args__)
class Payment(Record,db.Model):
    bill_id=FK('bill',nullable=False); receipt_number=C(unique=True,nullable=False); payment_date=C(db.DateTime,default=utcnow); amount=money(nullable=False); method=C(nullable=False); transaction_reference=C(); received_by=FK('user_account'); notes=C(db.Text); request_key=C(unique=True,nullable=False)
    __table_args__=(CheckConstraint('amount > 0',name='positive_payment'),Record.__table_args__)
class SalaryPayment(Record,db.Model):
    employee_id=FK('employee',nullable=False); salary_month=C(db.String(7),nullable=False); period_start=C(db.Date,nullable=False); period_end=C(db.Date,nullable=False); base_amount=money(nullable=False); allowances=money(nullable=False); overtime_amount=money(nullable=False); deductions=money(nullable=False); payment_date=C(db.DateTime,default=utcnow); method=C(nullable=False); reference=C(); recorded_by=FK('user_account'); approved_by=FK('user_account')
    __table_args__=(UniqueConstraint('employee_id','salary_month',name='one_salary_per_month'),CheckConstraint('base_amount + allowances + overtime_amount - deductions >= 0',name='positive_net_salary'),Record.__table_args__)
class Expense(Record,db.Model):
    expense_date=C(db.Date,nullable=False); category=C(nullable=False); description=C(db.Text,nullable=False); payee_name=C(); payee_contact=C(); amount=money(nullable=False); currency=C(db.String(3),default='PKR'); method=C(nullable=False); invoice_number=C(); receipt_file=C(); cost_centre=C(); recorded_by=FK('user_account'); approved_by=FK('user_account'); notes=C(db.Text)
    __table_args__=(CheckConstraint("amount > 0 AND category NOT IN ('salary','salaries','payroll')",name='paid_non_salary_expense'),Record.__table_args__)
class AuditEvent(Record,db.Model):
    actor_id=FK('user_account'); action=C(nullable=False); entity=C(nullable=False); record_id=C(db.Integer,nullable=False)

# Portable CHECK constraints; MySQL 8.0.16+ enforces these in InnoDB.
for model,expression,name in [
    (Doctor,'consultation_fee >= 0','doctor_fee'),
    (Medicine,'selling_price >= 0 AND reorder_level >= 0','medicine_price_stock'),
    (MedicineBatch,'manufacturing_date IS NULL OR expiry_date >= manufacturing_date','batch_dates'),
    (Visit,"consultation_fee >= 0 AND status IN ('active','completed')",'visit_state'),
    (Appointment,"status IN ('scheduled','checked_in','completed','cancelled')",'appointment_state'),
    (PharmacySale,"status IN ('draft','posted')",'sale_state'),
    (LabTest,'standard_fee >= 0','lab_fee'),
    (UltrasoundType,'standard_fee >= 0','scan_fee'),
    (LabOrder,"charged_fee >= 0 AND status IN ('requested','completed','cancelled')",'lab_order_state'),
    (UltrasoundOrder,"charged_fee >= 0 AND status IN ('requested','completed','cancelled')",'scan_order_state'),
    (LabReport,"version_number > 0 AND status IN ('draft','verified','released','amended')",'lab_report_state'),
    (UltrasoundReport,"version_number > 0 AND status IN ('draft','verified','released','amended')",'scan_report_state'),
    (Specimen,"status IN ('pending','collected','received','accepted','rejected') AND (status <> 'rejected' OR rejection_reason IS NOT NULL)",'specimen_state'),
    (Bill,"status IN ('issued','void') AND currency = 'PKR'",'bill_state'),
    (SalaryPayment,'base_amount >= 0 AND allowances >= 0 AND overtime_amount >= 0 AND deductions >= 0 AND period_end >= period_start','salary_components'),
    (Employee,'base_monthly_salary >= 0','employee_salary'),
]: model.__table__.append_constraint(CheckConstraint(expression,name=name))

from sqlalchemy import event
from sqlalchemy.engine import Engine
import sqlite3
@event.listens_for(Engine,'connect')
def sqlite_foreign_keys(connection,record):
    if isinstance(connection,sqlite3.Connection):
        connection.execute('PRAGMA foreign_keys=ON')
