"""UI registry: department navigation and explicit editable field allowlists."""
from .models import *
ROLES=['Administrator','Receptionist','Doctor','Pharmacist','Lab Technician','Diagnostic Verifier','Ultrasound Operator','Accountant']
GROUPS={
'Patients':['patient'], 'Appointments and Visits':['appointment','visit'], 'Doctors':['doctor'],
'Pharmacy':['medicine','medicine_batch','stock_movement','pharmacy_sale'],
'Laboratory':['lab_order','specimen','lab_report','lab_result','lab_test','lab_test_parameter'],
'Ultrasound':['ultrasound_order','ultrasound_report','ultrasound_type'],
'Billing and Payments':['bill','payment'], 'Staff and Salaries':['employee','salary_payment'],
'Expenses and Finance':['expense'], 'Administration':['user_account','audit_event']}
ACCESS={
'patient':['Receptionist','Doctor','Pharmacist','Lab Technician','Diagnostic Verifier','Ultrasound Operator','Accountant'],
'appointment':['Receptionist','Doctor'], 'visit':['Receptionist','Doctor'], 'doctor':['Receptionist','Doctor'],
'medicine':['Pharmacist'], 'medicine_batch':['Pharmacist'], 'stock_movement':['Pharmacist'], 'pharmacy_sale':['Pharmacist'],
'lab_order':['Doctor','Lab Technician','Diagnostic Verifier'], 'specimen':['Lab Technician','Diagnostic Verifier'], 'lab_report':['Doctor','Lab Technician','Diagnostic Verifier'], 'lab_result':['Doctor','Lab Technician','Diagnostic Verifier'], 'lab_test':['Doctor','Lab Technician','Diagnostic Verifier'], 'lab_test_parameter':['Lab Technician','Diagnostic Verifier'],
'ultrasound_order':['Doctor','Ultrasound Operator','Diagnostic Verifier'], 'ultrasound_report':['Doctor','Ultrasound Operator','Diagnostic Verifier'], 'ultrasound_type':['Doctor','Ultrasound Operator','Diagnostic Verifier'],
'bill':['Receptionist','Accountant','Pharmacist'], 'payment':['Receptionist','Accountant'], 'employee':['Accountant'], 'salary_payment':['Accountant'], 'expense':['Accountant'], 'user_account':[], 'audit_event':[]}
WRITE={**ACCESS,'patient':['Receptionist'],'doctor':[], 'visit':['Receptionist','Doctor'],'lab_order':['Doctor'],'ultrasound_order':['Doctor'],'lab_report':['Lab Technician'],'lab_result':['Lab Technician'],'ultrasound_report':['Ultrasound Operator'],'lab_test':[],'lab_test_parameter':[],'ultrasound_type':[],'employee':[],'bill':[],'audit_event':[]}
MODELS={m.__tablename__:m for m in [Patient,Doctor,Appointment,Visit,Medicine,MedicineBatch,StockMovement,PharmacySale,LabTest,LabTestParameter,LabOrder,Specimen,LabReport,LabResult,UltrasoundType,UltrasoundOrder,UltrasoundReport,Bill,Payment,SalaryPayment,Expense,Employee,UserAccount,AuditEvent]}
FIELDS={
'patient':'full_name date_of_birth gender phone email address emergency_contact_name emergency_contact_phone active',
'doctor':'full_name specialty qualification registration_number phone email consultation_fee room_number active',
'appointment':'patient_id doctor_id scheduled_start scheduled_end appointment_type reason priority',
'visit':'patient_id doctor_id appointment_id symptoms diagnosis clinical_notes temperature blood_pressure pulse weight consultation_fee follow_up_date',
'medicine':'generic_name brand_name strength dosage_form stock_unit manufacturer category storage_instructions prescription_required selling_price reorder_level active',
'medicine_batch':'medicine_id batch_number manufacturing_date expiry_date supplier_name supplier_contact purchase_invoice_number received_date storage_location',
'stock_movement':'batch_id quantity_change unit_purchase_cost reason',
'lab_test':'test_code test_name category specimen_requirement sample_volume container_type preparation_instructions testing_method expected_turnaround_time standard_fee active',
'lab_test_parameter':'lab_test_id parameter_name result_type unit display_order active',
'lab_order':'visit_id lab_test_id requesting_doctor_id priority clinical_notes charged_fee assigned_technician',
'specimen':'lab_order_id specimen_type collection_site container volume condition storage_location disposal_date',
'lab_report':'lab_order_id result_summary interpretation',
'lab_result':'report_id parameter_id specimen_id numeric_result text_result unit reference_range abnormal_flag critical_flag testing_method analyser_identifier',
'ultrasound_type':'scan_code scan_name body_region preparation_instructions expected_duration standard_fee active',
'ultrasound_order':'visit_id ultrasound_type_id requesting_doctor_id priority clinical_indication scheduled_time assigned_operator charged_fee',
'ultrasound_report':'ultrasound_order_id scan_date operator findings measurements_summary impression study_link',
'payment':'bill_id amount method transaction_reference notes',
'employee':'full_name job_title department phone email address emergency_contact hire_date employment_type base_monthly_salary active',
'salary_payment':'employee_id salary_month base_amount allowances overtime_amount deductions method reference',
'expense':'expense_date category description payee_name payee_contact amount method invoice_number cost_centre notes',
'user_account':'employee_id username active',
}
EDITABLE={'patient','doctor','medicine','lab_test','lab_test_parameter','ultrasound_type','employee','user_account','visit','lab_report','ultrasound_report','lab_result','ultrasound_order'}

def can(user,entity,write=False):
    names={r.name for r in user.roles}
    return 'Administrator' in names or bool(names & set((WRITE if write else ACCESS).get(entity,[])))
def label(name): return 'Record number' if name=='id' else name.replace('_id','').replace('_',' ').title()
def display(obj):
    for f in ['full_name','test_name','scan_name','generic_name','parameter_name','username','bill_number','order_number','report_number','batch_number','receipt_number','barcode']:
        if getattr(obj,f,None): return str(getattr(obj,f))+' · #'+str(obj.id)
    return label(obj.__tablename__)+' #'+str(obj.id)

MODELS['pharmacy_sale_item']=PharmacySaleItem
ACCESS['pharmacy_sale_item']=['Pharmacist']
WRITE['pharmacy_sale_item']=[]

def field_value(obj,name):
    value=getattr(obj,name)
    col=obj.__table__.c[name]
    if value is not None and col.foreign_keys:
        target=next(iter(col.foreign_keys)).column.table.name
        model=MODELS.get(target)
        if model:
            linked=db.session.get(model,value)
            if linked: return display(linked)
    return value
