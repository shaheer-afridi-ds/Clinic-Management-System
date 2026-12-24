"""Transaction services. Call once per request, commit only after success.
All writers of stock/payments lock their parent row before reading totals.
"""
from decimal import Decimal, InvalidOperation
from datetime import date
from uuid import uuid4
from sqlalchemy import select, func
from .models import *
class RuleError(ValueError): pass
def number(prefix): return prefix+'-'+uuid4().hex[:12].upper()
def cash(value):
    try: result=Decimal(str(value))
    except InvalidOperation: raise RuleError('Enter a valid amount.')
    if not result.is_finite() or result > Decimal('9999999999.99') or result < 0 or result != result.quantize(Decimal('.01')): raise RuleError('Use a non-negative amount with at most two decimal places.')
    return result

def lock(model,id):
    item=db.session.execute(select(model).where(model.id==id).with_for_update().execution_options(populate_existing=True)).scalar_one_or_none()
    if not item: raise RuleError('The referenced record does not exist.')
    return item

def audit(obj, action, actor):
    obj.updated_by=actor
    if obj.created_by is None: obj.created_by=actor
    db.session.flush()
    db.session.add(AuditEvent(actor_id=actor,action=action,entity=obj.__tablename__,record_id=obj.id))
def stock(batch_id): return db.session.scalar(select(func.coalesce(func.sum(StockMovement.quantity_change),0)).where(StockMovement.batch_id==batch_id))
def paid(bill_id): return db.session.scalar(select(func.coalesce(func.sum(Payment.amount),0)).where(Payment.bill_id==bill_id))
def issue(source, amount, actor, subtotal=None, discount=0, tax=0):
    field={Visit:'visit_id',PharmacySale:'sale_id',LabOrder:'lab_order_id',UltrasoundOrder:'ultrasound_order_id'}[type(source)]
    db.session.flush()
    bill=Bill(bill_number=number('BILL'),subtotal=cash(amount if subtotal is None else subtotal),final_amount=cash(amount),discount_amount=cash(discount),tax_amount=cash(tax),issued_by=actor,**{field:source.id})
    db.session.add(bill); audit(bill,'issued',actor); return bill

def collect(bill_id,amount,method,key,actor,**extra):
    bill=lock(Bill,bill_id)
    existing=db.session.scalar(select(Payment).where(Payment.request_key==key))
    if existing:
        if existing.bill_id!=bill_id or existing.amount!=cash(amount): raise RuleError('Request token has already been used.')
        return existing
    amount=cash(amount)
    if bill.status=='void' or amount<=0 or amount>bill.final_amount-paid(bill.id): raise RuleError('Payment must be positive and cannot exceed the remaining balance.')
    p=Payment(bill_id=bill.id,amount=amount,method=method,request_key=key,receipt_number=number('RCPT'),received_by=actor,**extra)
    db.session.add(p); audit(p,'collected',actor); return p

def void_bill(id,reason,actor):
    bill=lock(Bill,id)
    if not reason.strip() or paid(id)>0: raise RuleError('Only unpaid bills can be voided; a reason is required.')
    bill.status='void'; bill.void_reason=reason; audit(bill,'voided',actor)

def book(data,actor):
    doctor=lock(Doctor,data['doctor_id'])
    if not doctor.active or not lock(Patient,data['patient_id']).active: raise RuleError('Patient and doctor must be active.')
    start,end=data['scheduled_start'],data['scheduled_end']
    if end<=start: raise RuleError('End must be after start.')
    clash=db.session.scalar(select(Appointment.id).where(Appointment.doctor_id==doctor.id,Appointment.status.in_(['scheduled','checked_in']),Appointment.scheduled_start<end,Appointment.scheduled_end>start))
    if clash: raise RuleError('Doctor already has an appointment in this time slot.')
    obj=Appointment(**data,booking_number=number('APT'),booked_by=actor,status='scheduled'); db.session.add(obj); audit(obj,'booked',actor); return obj

def visit(data,actor):
    doctor=lock(Doctor,data['doctor_id'])
    if not doctor.active or not lock(Patient,data['patient_id']).active: raise RuleError('Patient and doctor must be active.')
    if data.get('appointment_id'):
        a=lock(Appointment,data['appointment_id'])
        if (a.patient_id,a.doctor_id)!=(data['patient_id'],doctor.id) or a.status not in ['scheduled','checked_in']: raise RuleError('Appointment does not match this patient and doctor, or is no longer active.')
        if db.session.scalar(select(Visit.id).where(Visit.appointment_id==a.id)): raise RuleError('Appointment already has a visit.')
        a.status='completed'
    data.setdefault('consultation_fee',doctor.consultation_fee)
    obj=Visit(**data); db.session.add(obj); audit(obj,'opened',actor); issue(obj,obj.consultation_fee,actor); return obj

def adjust(batch_id,quantity,reason,actor,cost=0):
    lock(MedicineBatch,batch_id)
    if not quantity or not reason.strip() or stock(batch_id)+quantity<0: raise RuleError('Adjustment needs a reason and must leave non-negative stock.')
    obj=StockMovement(batch_id=batch_id,quantity_change=quantity,movement_type='receipt' if quantity>0 else 'adjustment',reason=reason,unit_purchase_cost=cash(cost),recorded_by=actor)
    db.session.add(obj); audit(obj,'stock recorded',actor); return obj

def post_sale(lines,patient_id,key,actor,notes=None):
    if not lines: raise RuleError('A sale requires at least one item.')
    # Stable lock order prevents deadlocks across multi-batch sales.
    batches={id:lock(MedicineBatch,id) for id in sorted({int(x['batch_id']) for x in lines})}
    old=db.session.scalar(select(PharmacySale).where(PharmacySale.request_key==key))
    if old: return old
    sale=PharmacySale(receipt_number=number('SALE'),patient_id=patient_id,request_key=key,status='posted',posted_at=utcnow(),notes=notes); db.session.add(sale); db.session.flush(); total=Decimal('0'); subtotal=Decimal('0'); discount=Decimal('0'); tax=Decimal('0')
    for line in lines:
        batch=batches[int(line['batch_id'])]; medicine=db.session.get(Medicine,batch.medicine_id); quantity=int(line['quantity'])
        if not medicine.active or batch.expiry_date<localday() or quantity<=0 or stock(batch.id)<quantity: raise RuleError('Expired, inactive or insufficient stock; sale was not posted.')
        item=PharmacySaleItem(sale_id=sale.id,batch_id=batch.id,quantity=quantity,unit_selling_price=medicine.selling_price,discount_amount=cash(line.get('discount_amount',0)),tax_amount=cash(line.get('tax_amount',0)))
        if item.discount_amount>quantity*item.unit_selling_price: raise RuleError('Discount exceeds the line subtotal.')
        db.session.add(item); db.session.flush()
        db.session.add(StockMovement(batch_id=batch.id,sale_item_id=item.id,quantity_change=-quantity,movement_type='sale',reason='Posted sale',recorded_by=actor)); db.session.flush(); total+=item.line_total; subtotal+=quantity*item.unit_selling_price; discount+=item.discount_amount; tax+=item.tax_amount
    issue(sale,total,actor,subtotal=subtotal,discount=discount,tax=tax); audit(sale,'posted',actor); return sale

def order(model,data,actor):
    v=lock(Visit,data['visit_id'])
    if v.status!='active': raise RuleError('Orders require an active visit.')
    if data.get('requesting_doctor_id',v.doctor_id)!=v.doctor_id: raise RuleError('Requesting doctor must match visit.')
    data['requesting_doctor_id']=v.doctor_id
    kind=LabTest if model==LabOrder else UltrasoundType; field='lab_test_id' if model==LabOrder else 'ultrasound_type_id'
    definition=lock(kind,data[field])
    if not definition.active: raise RuleError('Service is inactive.')
    data.setdefault('charged_fee',definition.standard_fee)
    obj=model(**data,order_number=number('LAB' if model==LabOrder else 'US')); db.session.add(obj); audit(obj,'ordered',actor); issue(obj,obj.charged_fee,actor); return obj

def new_report(model,order_id,actor,previous=None,reason=None):
    lab=model==LabReport; field='lab_order_id' if lab else 'ultrasound_order_id'; order=lock(LabOrder if lab else UltrasoundOrder,order_id)
    if order.status=='cancelled': raise RuleError('Cancelled orders cannot receive reports.')
    version=(db.session.scalar(select(func.max(model.version_number)).where(getattr(model,field)==order_id)) or 0)+1
    if version>1 and not previous: raise RuleError('Use Amend on the latest released report.')
    if previous and (previous.status not in ['released','amended'] or previous.version_number!=version-1 or not reason): raise RuleError('Only the latest released version can be amended; provide a reason.')
    report=model(**{field:order_id},version_number=version,report_number=number('RPT'),status='draft',prepared_by=actor,amendment_reason=reason)
    if previous:
        for name in (['result_summary','interpretation'] if lab else ['scan_date','operator','findings','measurements_summary','impression','study_link']): setattr(report,name,getattr(previous,name))
    db.session.add(report); db.session.flush()
    if previous and lab:
        for result in db.session.scalars(select(LabResult).where(LabResult.report_id==previous.id)):
            fields={c.name:getattr(result,c.name) for c in LabResult.__table__.columns if c.name not in ['id','created_at','updated_at','created_by','updated_by','report_id']}
            db.session.add(LabResult(report_id=report.id,**fields))
    audit(report,'amendment created' if previous else 'draft created',actor); return report

def result(data,actor,obj=None):
    report=lock(LabReport,data['report_id'])
    if report.status!='draft': raise RuleError('Only draft reports can be edited.')
    order=db.session.get(LabOrder,report.lab_order_id); parameter=lock(LabTestParameter,data['parameter_id'])
    if parameter.lab_test_id!=order.lab_test_id: raise RuleError('Parameter belongs to another test.')
    if data.get('specimen_id'):
        specimen=lock(Specimen,data['specimen_id'])
        if specimen.lab_order_id!=order.id or specimen.status!='accepted': raise RuleError('Use an accepted specimen from this order.')
    if (data.get('numeric_result') is None)==(not data.get('text_result')): raise RuleError('Provide exactly one numeric or text result.')
    data.setdefault('unit',parameter.unit); data['tested_by']=actor
    obj=obj or LabResult();
    for k,v in data.items(): setattr(obj,k,v)
    db.session.add(obj); audit(obj,'result saved',actor); return obj

def report_transition(model,id,action,actor):
    r=lock(model,id)
    if action=='verify':
        if r.status!='draft': raise RuleError('Only drafts can be verified.')
        if model==LabReport:
            order=db.session.get(LabOrder,r.lab_order_id)
            needed=set(db.session.scalars(select(LabTestParameter.id).where(LabTestParameter.lab_test_id==order.lab_test_id,LabTestParameter.active==True)))
            found=set(db.session.scalars(select(LabResult.parameter_id).where(LabResult.report_id==r.id)))
            if not needed or not needed.issubset(found): raise RuleError('Enter all active test parameters before verification.')
        elif not r.findings or not r.impression: raise RuleError('Findings and impression are required.')
        r.status='verified'; r.verified_by=actor; r.verified_at=utcnow()
    elif action=='release':
        if r.status!='verified': raise RuleError('Verify before release.')
        r.status='amended' if r.version_number>1 else 'released'; r.released_at=utcnow()
        o=db.session.get(LabOrder if model==LabReport else UltrasoundOrder,r.lab_order_id if model==LabReport else r.ultrasound_order_id); o.status='completed'; o.completion_date=utcnow()
    else: raise RuleError('Unknown transition.')
    audit(r,action,actor); return r
