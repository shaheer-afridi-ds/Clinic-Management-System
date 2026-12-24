from datetime import date,datetime,timedelta
from decimal import Decimal
from uuid import uuid4
import pytest
from sqlalchemy import select,func
from sqlalchemy.exc import IntegrityError
from app.models import *
from app import services as s
from app.catalog import MODELS,FIELDS

def login(client,username='admin'):
    return client.post('/login',data={'username':username,'password':'Demo-Aura-2026!'},follow_redirects=True)
def test_login_root_and_logout(client):
    assert client.get('/').status_code==302
    r=client.get('/',follow_redirects=True); assert b'Sign in to AURA' in r.data
    assert login(client).status_code==200
    assert client.post('/logout').status_code==302
    assert client.get('/api/records/patient').status_code==401

def test_every_page_and_form(client,context):
    login(client)
    for entity,model in MODELS.items():
        assert client.get('/records/'+entity).status_code==200,entity
        obj=db.session.scalar(select(model))
        if obj: assert client.get(f'/records/{entity}/{obj.id}').status_code==200,entity
        if entity in FIELDS: assert client.get('/records/'+entity+'/new').status_code==200,entity
    assert client.get('/pharmacy/sale').status_code==200
    assert client.get('/search?q=Demo').status_code==200

def test_permissions(client):
    login(client,'reception')
    assert client.get('/records/salary_payment').status_code==403
    assert client.get('/api/records/expense').status_code==403
    assert client.post('/records/medicine/new',data={'generic_name':'Denied'}).status_code==403

def test_patient_booking_walkin(client,context):
    login(client)
    r=client.post('/records/patient/new',data={'full_name':'Synthetic Test Patient','active':'1'}); assert r.status_code==302
    patient=db.session.scalar(select(Patient).where(Patient.full_name=='Synthetic Test Patient'))
    start=datetime(2035,1,1,5); data=dict(patient_id=patient.id,doctor_id=1,scheduled_start=start,scheduled_end=start+timedelta(minutes=30))
    s.book(data,1); db.session.flush()
    with pytest.raises(s.RuleError): s.book(data,1)
    v=s.visit(dict(patient_id=patient.id,doctor_id=1),1)
    assert v.appointment_id is None
    assert db.session.scalar(select(Bill).where(Bill.visit_id==v.id)) is not None

def test_sale_atomic_and_idempotent(context):
    before=s.stock(4); key=uuid4().hex
    sale=s.post_sale([dict(batch_id=4,quantity=2)],1,key,1)
    assert s.stock(4)==before-2
    assert s.post_sale([dict(batch_id=4,quantity=2)],1,key,1).id==sale.id
    assert s.stock(4)==before-2
    assert db.session.scalar(select(func.count()).select_from(StockMovement).where(StockMovement.sale_item_id.in_(select(PharmacySaleItem.id).where(PharmacySaleItem.sale_id==sale.id))))==1

def test_expired_and_insufficient(context):
    for batch,quantity in [(1,1),(4,100000)]:
        with pytest.raises(s.RuleError): s.post_sale([dict(batch_id=batch,quantity=quantity)],1,uuid4().hex,1)
        db.session.rollback()

def test_payment_balance_and_void(context):
    bill=db.session.scalar(select(Bill).where(~Bill.id.in_(select(Payment.bill_id))))
    key=uuid4().hex; s.collect(bill.id,100,'cash',key,1); assert s.paid(bill.id)==100
    s.collect(bill.id,100,'cash',key,1); assert s.paid(bill.id)==100
    with pytest.raises(s.RuleError): s.collect(bill.id,bill.final_amount,'cash',uuid4().hex,1)
    with pytest.raises(s.RuleError): s.void_bill(bill.id,'Test',1)

def test_lab_relations_and_immutability(context):
    r=db.session.scalar(select(LabReport).where(LabReport.status=='draft'))
    order=db.session.get(LabOrder,r.lab_order_id)
    unrelated=db.session.scalar(select(LabTestParameter).where(LabTestParameter.lab_test_id!=order.lab_test_id))
    with pytest.raises(s.RuleError): s.result(dict(report_id=r.id,parameter_id=unrelated.id,numeric_result=1),1)
    parameter=db.session.scalar(select(LabTestParameter).where(LabTestParameter.lab_test_id==order.lab_test_id))
    specimen=db.session.scalar(select(Specimen).where(Specimen.lab_order_id!=order.id))
    with pytest.raises(s.RuleError): s.result(dict(report_id=r.id,parameter_id=parameter.id,specimen_id=specimen.id,numeric_result=1),1)
    released=db.session.scalar(select(LabReport).where(LabReport.status=='released',LabReport.lab_order_id==3))
    with pytest.raises(s.RuleError): s.result(dict(report_id=released.id,parameter_id=parameter.id,numeric_result=1),1)
    old=released.result_summary; amendment=s.new_report(LabReport,released.lab_order_id,1,released,'Correction')
    assert amendment.version_number==2 and released.result_summary==old and released.status=='released'

def test_salary_unique(context):
    first=db.session.scalar(select(SalaryPayment)); duplicate=SalaryPayment(employee_id=first.employee_id,salary_month=first.salary_month,period_start=first.period_start,period_end=first.period_end,base_amount=1,method='cash')
    db.session.add(duplicate)
    with pytest.raises(IntegrityError): db.session.flush()

def test_bill_exactly_one_source(context):
    db.session.add(Bill(bill_number=uuid4().hex,subtotal=1,discount_amount=0,tax_amount=0,final_amount=1))
    with pytest.raises(IntegrityError): db.session.flush()

def test_released_edit_denied(client,context):
    login(client); r=db.session.scalar(select(LabReport).where(LabReport.status=='released'))
    assert client.post(f'/records/lab_report/{r.id}/edit',data={'result_summary':'Changed'}).status_code==403
    assert client.get(f'/print/lab_report/{r.id}').status_code==200

def test_csrf_enforced(app):
    app.config['WTF_CSRF_ENABLED']=True
    try: assert app.test_client().post('/login',data={'username':'admin'}).status_code==400
    finally: app.config['WTF_CSRF_ENABLED']=False

def test_protected_upload_and_download(client,context,tmp_path,app):
    from io import BytesIO
    app.config['UPLOAD_FOLDER']=str(tmp_path)
    login(client,'lab')
    r=db.session.scalar(select(LabReport).where(LabReport.status=='draft'))
    response=client.post(f'/files/lab_report/{r.id}',data={'file':(BytesIO(b'%PDF-1.4\nSynthetic report'),'report.pdf')},content_type='multipart/form-data')
    assert response.status_code==302
    assert client.get(f'/files/lab_report/{r.id}').status_code==200
    client.post('/logout'); assert client.get(f'/files/lab_report/{r.id}').status_code==302
    login(client,'reception'); assert client.get(f'/files/lab_report/{r.id}').status_code==403

def test_specimen_queue_actions(client,context):
    login(client,'lab')
    response=client.post('/records/specimen/new',data={'lab_order_id':1,'specimen_type':'Blood'})
    assert response.status_code==302
    path=response.headers['Location']
    for action in ['collect','receive','reject']:
        r=client.post(path+'/action',data={'action':action,'reason':'Synthetic unsuitable specimen'}); assert r.status_code==302
    specimen=db.session.scalar(select(Specimen).order_by(Specimen.id.desc()))
    assert specimen.status=='rejected' and specimen.received_by and specimen.collected_by

def test_financial_immutability(context):
    p=db.session.scalar(select(Payment)); p.amount+=1
    with pytest.raises(s.RuleError): db.session.flush()
    db.session.rollback()
    bill=db.session.scalar(select(Bill)); bill.final_amount+=1
    with pytest.raises(s.RuleError): db.session.flush()

def test_pharmacy_post_route(client,context):
    login(client,'pharmacist')
    before=s.stock(10)
    payload={'batch_id':'10','quantity':'1','discount':'0','tax':'0','request_key':uuid4().hex}
    assert client.post('/pharmacy/sale',data=payload).status_code==302
    db.session.expire_all(); assert s.stock(10)==before-1
    assert client.post('/pharmacy/sale',data=payload).status_code==302
    assert s.stock(10)==before-1

def test_sale_bill_preserves_discounts_and_tax(context):
    sale=s.post_sale([dict(batch_id=4,quantity=2,discount_amount='1.00',tax_amount='2.00')],1,uuid4().hex,1)
    bill=db.session.scalar(select(Bill).where(Bill.sale_id==sale.id))
    assert bill.discount_amount==1 and bill.tax_amount==2
    assert bill.final_amount==bill.subtotal-1+2
