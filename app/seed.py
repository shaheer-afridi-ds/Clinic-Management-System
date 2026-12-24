import os,calendar
from datetime import date,datetime,timedelta
from decimal import Decimal
import click
from flask.cli import with_appcontext
from werkzeug.security import generate_password_hash
from sqlalchemy import select
from .models import *
from .catalog import ROLES
from . import services as s
@click.command('seed')
@with_appcontext
def seed_command():
    if db.session.scalar(select(UserAccount.id).limit(1)):
        click.echo('Seed skipped: accounts already exist. Nothing deleted.'); return
    password=os.getenv('DEMO_PASSWORD','')
    if len(password)<12: raise click.ClickException('Set DEMO_PASSWORD with at least 12 characters.')
    seed(password); click.echo('Synthetic data created. Username admin; password from DEMO_PASSWORD.')
def _seed(password):
    today=localday(); now=datetime.combine(today,datetime.min.time()); roles=[Role(name=n) for n in ROLES]; db.session.add_all(roles); db.session.flush(); users=[]
    for i in range(12):
        e=Employee(employee_number=f'DEMO-EMP-{i:03}',full_name=f'Demo Staff {i+1:02}',job_title=ROLES[i%8],department='Clinical services',email=f'staff{i}@example.com',phone=f'SYNTHETIC-{i:04}',hire_date=today-timedelta(days=365),employment_type='Full time',base_monthly_salary=45000+i*2500); db.session.add(e); db.session.flush()
        u=UserAccount(employee_id=e.id,username=['admin','reception','doctor','pharmacist','lab','verifier','ultrasound','accountant'][i] if i<8 else f'staff{i+1}',password_hash=generate_password_hash(password),roles=[roles[i%8]],password_changed_at=utcnow()); db.session.add(u); users.append(u)
    db.session.flush(); actor=users[0].id
    patients=[Patient(mrn=f'DEMO-MRN-{i:04}',full_name=f'Synthetic Patient {i+1:02}',date_of_birth=date(1970+i%30,1+i%12,1+i%27),gender=['Female','Male'][i%2],phone=f'SYNTHETIC-P-{i:04}',email=f'patient{i}@example.com',address='Fictional address, Kohat Road') for i in range(40)]
    doctors=[Doctor(full_name=f'Dr Demo {i+1}',specialty=['General medicine','Internal medicine','Paediatrics','Radiology','Family medicine','General medicine'][i],qualification='Synthetic MBBS',registration_number=f'DEMO-REG-{i}',consultation_fee=1000+i*200,room_number=str(101+i)) for i in range(6)]
    db.session.add_all(patients+doctors); db.session.flush(); visits=[]
    for i in range(50):
        start=now+timedelta(days=i//10-2,hours=4+i%10)
        a=s.book(dict(patient_id=patients[i%40].id,doctor_id=doctors[i%6].id,scheduled_start=start,scheduled_end=start+timedelta(minutes=30),appointment_type='Consultation',reason='Synthetic follow-up'),actor)
        if i<30: visits.append(s.visit(dict(patient_id=a.patient_id,doctor_id=a.doctor_id,appointment_id=a.id,symptoms='Demonstration symptoms'),actor))
        elif i<34: a.status='cancelled'; a.cancellation_reason='Synthetic scheduling change'
        elif i<38: a.status='checked_in'; a.check_in_time=utcnow()
    for i in range(5): visits.append(s.visit(dict(patient_id=patients[30+i].id,doctor_id=doctors[i].id,symptoms='Synthetic walk-in'),actor))
    batches=[]
    mednames=['Paracetamol','Amoxicillin','Cetirizine','Omeprazole','Metformin','Amlodipine','Losartan','Ibuprofen','Azithromycin','Salbutamol','ORS','Ferrous sulfate','Folic acid','Calcium','Vitamin D','Loratadine','Pantoprazole','Montelukast','Atorvastatin','Clopidogrel','Aspirin','Zinc','Doxycycline','Cefixime','Dextromethorphan']
    for i,name in enumerate(mednames):
        m=Medicine(generic_name=name,brand_name='Demo '+name,strength='Demo pack',dosage_form='Tablet',stock_unit='unit',manufacturer='Fictional Pharma',selling_price=Decimal(10+i*5),reorder_level=20,prescription_required=True); db.session.add(m); db.session.flush()
        for j in range(2):
            b=MedicineBatch(medicine_id=m.id,batch_number=f'DEMO-{i}-{j}',manufacturing_date=today-timedelta(days=180),expiry_date=today+timedelta(days=-10 if i==0 and j==0 else 30+j*300+i),received_date=today,supplier_name='Fictional supply co'); db.session.add(b); db.session.flush(); s.adjust(b.id,10 if i%8==0 else 100,'Synthetic opening receipt',actor,5); batches.append(b)
    for i in range(12): s.post_sale([dict(batch_id=batches[2+i*2].id,quantity=2)],patients[i].id,f'seed-sale-{i}',actor)
    s.adjust(batches[3].id,-1,'Synthetic damaged unit',actor)
    for i,name in enumerate(['Complete blood count','Blood glucose','Creatinine','Liver enzymes','Lipid profile','Thyroid screen','Urinalysis','CRP','HbA1c','Electrolytes']):
        test=LabTest(test_code=f'DEMO-T{i}',test_name=name,specimen_requirement='Blood',sample_volume='3 mL',container_type='Appropriate tube',testing_method='Demonstration',expected_turnaround_time='24 hours',standard_fee=500+i*100); db.session.add(test); db.session.flush(); params=[]
        for j in range(2):
            p=LabTestParameter(lab_test_id=test.id,parameter_name=['Haemoglobin','White cell count'][j] if i==0 else f'{name} parameter {j+1}',unit='demo units',display_order=j); db.session.add(p); params.append(p)
        db.session.flush(); order=s.order(LabOrder,dict(visit_id=visits[i].id,lab_test_id=test.id,assigned_technician=users[4].id),actor)
        db.session.add(Specimen(lab_order_id=order.id,barcode=f'DEMO-REJECT-{i}',status='rejected',rejection_reason='Synthetic insufficient volume',collected_at=utcnow(),collected_by=actor,received_at=utcnow(),received_by=actor))
        sp=Specimen(lab_order_id=order.id,barcode=f'DEMO-SP-{i}',status='accepted',specimen_type='Blood',collected_at=utcnow(),collected_by=actor,received_at=utcnow(),received_by=actor); db.session.add(sp); db.session.flush()
        report=s.new_report(LabReport,order.id,actor); report.result_summary='Synthetic demonstration results'
        for p in params: s.result(dict(report_id=report.id,parameter_id=p.id,specimen_id=sp.id,numeric_result=Decimal('12.5'),unit=p.unit,reference_range='Demo range 10–15'),actor)
        if i%4: s.report_transition(LabReport,report.id,'verify',actor)
        if i%4 in [2,3]: s.report_transition(LabReport,report.id,'release',actor)
        if i%4==3:
            amendment=s.new_report(LabReport,order.id,actor,report,'Synthetic correction'); amendment.interpretation='Corrected interpretation'; s.report_transition(LabReport,amendment.id,'verify',actor); s.report_transition(LabReport,amendment.id,'release',actor)
    for i,name in enumerate(['Abdomen','Pelvis','Renal','Thyroid','Soft tissue']):
        t=UltrasoundType(scan_code=f'DEMO-US-{i}',scan_name=name,expected_duration=20,standard_fee=1500+i*200); db.session.add(t); db.session.flush(); order=s.order(UltrasoundOrder,dict(visit_id=visits[10+i].id,ultrasound_type_id=t.id,scheduled_time=utcnow()+timedelta(hours=i),assigned_operator=users[6].id),actor)
        r=s.new_report(UltrasoundReport,order.id,actor); r.findings='Synthetic findings.'; r.impression='Demonstration only.'; r.operator=users[6].id; r.scan_date=utcnow()
        if i: s.report_transition(UltrasoundReport,r.id,'verify',actor)
        if i>1: s.report_transition(UltrasoundReport,r.id,'release',actor)
    for i,b in enumerate(list(db.session.scalars(select(Bill)))):
        if i%3: s.collect(b.id,b.final_amount if i%3==1 else b.final_amount/2,'cash',f'seed-payment-{i}',actor)
    month=today.replace(day=1)
    for i,u in enumerate(users): db.session.add(SalaryPayment(employee_id=u.employee_id,salary_month=month.strftime('%Y-%m'),period_start=month,period_end=month.replace(day=calendar.monthrange(month.year,month.month)[1]),base_amount=45000+i*2500,allowances=2000,overtime_amount=0,deductions=0,method='bank transfer',recorded_by=actor))
    for i,cat in enumerate(['rent','utilities','supplies','maintenance']): db.session.add(Expense(expense_date=today,category=cat,description='Synthetic paid '+cat,payee_name='Fictional vendor',amount=5000+i*1000,method='cash',recorded_by=actor))
    db.session.commit()

def seed(password):
    # Stable record numbers and values; dates are offsets from the run date.
    from itertools import count
    sequence=count(1); original=s.number
    s.number=lambda prefix: f'DEMO-{prefix}-{next(sequence):06}'
    try: return _seed(password)
    finally: s.number=original
