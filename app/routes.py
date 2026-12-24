import os, calendar
from pathlib import Path
from datetime import datetime,timedelta,date
from zoneinfo import ZoneInfo
from uuid import uuid4
from flask import Blueprint,render_template,request,redirect,url_for,flash,abort,current_app,send_file,jsonify
from flask_login import login_user,logout_user,login_required,current_user
from werkzeug.security import check_password_hash,generate_password_hash
from sqlalchemy import select,func,or_,String,Text,DateTime,Date,Boolean
from sqlalchemy.exc import IntegrityError
from .models import *
from .catalog import *
from . import services as s
from .validation import parse
web=Blueprint('web',__name__)
def allow(entity,write=False):
    if not can(current_user,entity,write): abort(403)
def bill_state(bill):
    if bill.status=='void': return 'void'
    collected=s.paid(bill.id)
    return 'paid' if collected==bill.final_amount else 'partial' if collected>0 else 'unpaid'
def get_model(entity):
    if entity not in MODELS: abort(404)
    return MODELS[entity]
def row(entity,id):
    obj=db.session.get(get_model(entity),id)
    if not obj: abort(404)
    return obj
@web.app_context_processor
def common(): return dict(groups=GROUPS,can=can,label=label,display=display,fields=FIELDS,editable=EDITABLE,models=MODELS,paid=s.paid,stock=s.stock,roles=ROLES,db=db,field_value=field_value,bill_state=bill_state)
@web.app_template_filter('value')
def value(v):
    if v is None: return '—'
    if isinstance(v,datetime): return v.replace(tzinfo=ZoneInfo('UTC')).astimezone(ZoneInfo('Asia/Karachi')).strftime('%d %b %Y · %H:%M')
    if isinstance(v,Decimal): return f'{v:,.2f}'
    return v
from decimal import Decimal
@web.route('/login',methods=['GET','POST'])
def login():
    if current_user.is_authenticated: return redirect(url_for('web.overview'))
    if request.method=='POST':
        user=db.session.scalar(select(UserAccount).where(UserAccount.username==request.form.get('username')))
        if user and user.active and (not user.locked_until or user.locked_until<=utcnow()) and check_password_hash(user.password_hash,request.form.get('password','')):
            user.failed_login_count=0; user.locked_until=None; user.last_login=utcnow(); db.session.commit(); login_user(user); return redirect(url_for('web.overview'))
        if user:
            user.failed_login_count+=1
            if user.failed_login_count>=5: user.locked_until=utcnow()+timedelta(minutes=15)
            db.session.commit()
        flash('Unable to sign in. Check credentials or try again after the lockout period.','error')
    return render_template('login.html')
@web.post('/logout')
@login_required
def logout(): logout_user(); return redirect(url_for('web.login'))
@web.get('/')
@login_required
def overview():
    today=datetime.now(ZoneInfo('Asia/Karachi')).date(); start=datetime.combine(today,datetime.min.time()).replace(tzinfo=ZoneInfo('Asia/Karachi')).astimezone(ZoneInfo('UTC')).replace(tzinfo=None)
    cards=[]
    def count(model,*clauses): return db.session.scalar(select(func.count()).select_from(model).where(*clauses))
    for entity,title,filters in [('appointment','Appointments today',[Appointment.scheduled_start>=start,Appointment.scheduled_start<start+timedelta(days=1)]),('appointment','Checked in',[Appointment.status=='checked_in']),('visit','Active visits',[Visit.status=='active']),('lab_order','Lab work pending',[LabOrder.status!='completed',LabOrder.status!='cancelled']),('ultrasound_order','Ultrasound pending',[UltrasoundOrder.status!='completed',UltrasoundOrder.status!='cancelled'])]:
        if can(current_user,entity): cards.append((title,count(MODELS[entity],*filters),entity))
    finance=None
    if can(current_user,'payment'):
        collected=db.session.scalar(select(func.coalesce(func.sum(Payment.amount),0)))
        billed=db.session.scalar(select(func.coalesce(func.sum(Bill.final_amount),0)).where(Bill.status!='void'))
        salaries=db.session.scalar(select(func.coalesce(func.sum(SalaryPayment.base_amount+SalaryPayment.allowances+SalaryPayment.overtime_amount-SalaryPayment.deductions),0)))
        expenses=db.session.scalar(select(func.coalesce(func.sum(Expense.amount),0)))
        finance=dict(collected=collected,billed=billed,outstanding=billed-collected)
        if can(current_user,'salary_payment'):
            finance.update(salaries=salaries,expenses=expenses,outflow=salaries+expenses)
    low=[]; expiring=[]
    if can(current_user,'medicine'):
        for m in db.session.scalars(select(Medicine).where(Medicine.active==True)):
            qty=db.session.scalar(select(func.coalesce(func.sum(StockMovement.quantity_change),0)).join(MedicineBatch,StockMovement.batch_id==MedicineBatch.id).where(MedicineBatch.medicine_id==m.id,MedicineBatch.expiry_date>=today))
            if qty<=m.reorder_level: low.append((m,qty))
        expiring=list(db.session.scalars(select(MedicineBatch).where(MedicineBatch.expiry_date<=today+timedelta(days=90)).order_by(MedicineBatch.expiry_date)))
    events=list(db.session.scalars(select(AuditEvent).order_by(AuditEvent.id.desc()).limit(30)))
    events=[e for e in events if can(current_user,e.entity)][:8]
    return render_template('overview.html',cards=cards,finance=finance,low=low,expiring=expiring,events=events)
@web.get('/records/<entity>')
@login_required
def listing(entity):
    model=get_model(entity); allow(entity); query=select(model); q=request.args.get('q','').strip(); status=request.args.get('status','')
    searchable=[c for c in model.__table__.columns if isinstance(c.type,(String,Text)) and c.name not in ['password_hash','clinical_notes','diagnosis']]
    if q and searchable: query=query.where(or_(*(c.ilike('%'+q+'%') for c in searchable)))
    if status and entity=='bill' and status in ['paid','partial','unpaid']:
        total=select(func.coalesce(func.sum(Payment.amount),0)).where(Payment.bill_id==Bill.id).scalar_subquery()
        query=query.where(Bill.status!='void', (total==Bill.final_amount) if status=='paid' else ((total>0)&(total<Bill.final_amount)) if status=='partial' else total==0)
    elif status and hasattr(model,'status'): query=query.where(model.status==status)
    page=db.paginate(query.order_by(model.id.desc()),page=request.args.get('page',1,type=int),per_page=15,error_out=False)
    columns=[c.name for c in model.__table__.columns if c.name not in ['password_hash','created_at','updated_at','created_by','updated_by']][:6]
    columns={'bill':['bill_number','issue_date','subtotal','final_amount','status'],'payment':['receipt_number','bill_id','payment_date','amount','method'],'appointment':['booking_number','patient_id','doctor_id','scheduled_start','status'],'lab_order':['order_number','visit_id','lab_test_id','priority','status'],'ultrasound_order':['order_number','visit_id','ultrasound_type_id','scheduled_time','status'],'salary_payment':['employee_id','salary_month','base_amount','allowances','deductions'],'pharmacy_sale':['receipt_number','patient_id','sale_date','status']}.get(entity,columns)
    if entity=='visit' and not any(r.name in ['Administrator','Doctor'] for r in current_user.roles): columns=['id','patient_id','doctor_id','visit_date','status']
    return render_template('list.html',entity=entity,page=page,columns=columns,q=q,status=status)
@web.get('/search')
@login_required
def search():
    q=request.args.get('q','').strip(); results=[]
    if q:
        for entity in ['patient','doctor','medicine','bill','lab_order','ultrasound_order']:
            if not can(current_user,entity): continue
            m=MODELS[entity]; cols=[c for c in m.__table__.columns if isinstance(c.type,String)]
            for o in db.session.scalars(select(m).where(or_(*(c.ilike('%'+q+'%') for c in cols))).limit(10)): results.append((entity,o))
    return render_template('search.html',results=results,q=q)

def form_fields(entity,obj=None):
    names=FIELDS.get(entity,'').split()
    if entity=='visit' and not any(r.name in ['Administrator','Doctor'] for r in current_user.roles): names=['patient_id','doctor_id','appointment_id','consultation_fee']
    if obj:
        if entity=='visit': names=[n for n in names if n not in ['patient_id','doctor_id','appointment_id','consultation_fee']]
        if entity in ['lab_report','ultrasound_report']: names=[n for n in names if not n.endswith('_order_id')]
        if entity=='lab_result': names=[n for n in names if n not in ['report_id','parameter_id']]
        if entity=='ultrasound_order': names=['scheduled_time','assigned_operator']
    return names
@web.route('/records/<entity>/new',methods=['GET','POST'])
@web.route('/records/<entity>/<int:id>/edit',methods=['GET','POST'])
@login_required
def edit(entity,id=None):
    model=get_model(entity); allow(entity,True); obj=row(entity,id) if id else None
    if entity not in FIELDS or (obj and entity not in EDITABLE): abort(403)
    if entity=='visit' and obj and not any(r.name in ['Administrator','Doctor'] for r in current_user.roles): abort(403)
    if obj and entity in ['lab_report','ultrasound_report'] and obj.status!='draft': abort(403)
    names=form_fields(entity,obj); errors={}
    if request.method=='POST':
        data,errors=parse(model,request.form,names)
        try:
            if errors: raise s.RuleError('Please correct the highlighted fields.')
            actor=current_user.id
            if obj:
                obj=s.lock(model,obj.id)
                if entity in ['lab_report','ultrasound_report'] and obj.status!='draft': raise s.RuleError('Only drafts can be edited.')
                if entity=='lab_result':
                    data.update(report_id=obj.report_id,parameter_id=obj.parameter_id); s.result(data,actor,obj)
                else:
                    for k,v in data.items(): setattr(obj,k,v)
                    s.audit(obj,'updated',actor)
            elif entity=='appointment': obj=s.book(data,actor)
            elif entity=='visit': obj=s.visit(data,actor)
            elif entity in ['lab_order','ultrasound_order']: obj=s.order(model,data,actor)
            elif entity in ['lab_report','ultrasound_report']:
                key='lab_order_id' if entity=='lab_report' else 'ultrasound_order_id'; obj=s.new_report(model,data.pop(key),actor)
                for k,v in data.items(): setattr(obj,k,v)
            elif entity=='lab_result': obj=s.result(data,actor)
            elif entity=='payment': obj=s.collect(data.pop('bill_id'),data.pop('amount'),data.pop('method'),request.form['request_key'],actor,**data)
            elif entity=='stock_movement': obj=s.adjust(data['batch_id'],data['quantity_change'],data['reason'],actor,data.get('unit_purchase_cost',0))
            else:
                if entity=='patient': data['mrn']=s.number('MRN')
                if entity=='employee': data['employee_number']=s.number('EMP')
                if entity=='specimen':
                    if s.lock(LabOrder,data['lab_order_id']).status=='cancelled': raise s.RuleError('Cancelled orders cannot receive specimens.')
                    data['barcode']=s.number('SPC')
                if entity=='salary_payment':
                    month=date.fromisoformat(data['salary_month']+'-01'); data.update(period_start=month,period_end=month.replace(day=calendar.monthrange(month.year,month.month)[1]),recorded_by=actor)
                if entity=='expense':
                    data['category']=data['category'].strip().lower()
                    if data['category'] in ['salary','salaries','payroll']: raise s.RuleError('Record salaries under Salary payments.')
                    data['recorded_by']=actor
                if entity=='user_account': data['password_hash']=generate_password_hash(request.form.get('password',''))
                obj=model(**data); db.session.add(obj); s.audit(obj,'created',actor)
            if entity=='user_account':
                password=request.form.get('password','')
                if (not id or password) and len(password)<12: raise s.RuleError('Passwords must contain at least 12 characters.')
                if password: obj.password_hash=generate_password_hash(password); obj.password_changed_at=utcnow()
                selected=request.form.getlist('roles'); obj.roles=list(db.session.scalars(select(Role).where(Role.name.in_(selected))))
                if not obj.roles: raise s.RuleError('Select at least one role.')
                if not obj.active: obj.deactivated_at=utcnow()
            db.session.commit(); flash('Record saved.','success'); return redirect(url_for('web.detail',entity=entity,id=obj.id))
        except (s.RuleError,ValueError,IntegrityError) as e:
            db.session.rollback(); flash(str(e) if not isinstance(e,IntegrityError) else 'A unique value, reference or database rule conflicts with this record.','error')
    controls=[]
    for name in names:
        col=model.__table__.c[name]; options=None; typ='text'
        if col.foreign_keys:
            target=next(iter(col.foreign_keys)).column.table.name; tm=MODELS.get(target)
            options=[(x.id,display(x)) for x in db.session.scalars(select(tm).order_by(tm.id.desc()).limit(500))] if tm else []
        elif isinstance(col.type,Boolean): typ='checkbox'
        elif isinstance(col.type,DateTime): typ='datetime-local'
        elif isinstance(col.type,Date): typ='date'
        elif isinstance(col.type,Text): typ='textarea'
        val=request.form.get(name) if request.method=='POST' else getattr(obj,name,None) if obj else request.args.get(name)
        if isinstance(val,datetime): val=val.replace(tzinfo=ZoneInfo('UTC')).astimezone(ZoneInfo('Asia/Karachi')).strftime('%Y-%m-%dT%H:%M')
        controls.append(dict(name=name,type=typ,options=options,value=val,required=not col.nullable and col.default is None))
    return render_template('form.html',entity=entity,obj=obj,controls=controls,errors=errors,request_key=request.form.get('request_key') or uuid4().hex)
@web.get('/records/<entity>/<int:id>')
@login_required
def detail(entity,id):
    allow(entity); obj=row(entity,id); related=[]
    if entity=='patient':
        for name in ['appointment','visit','pharmacy_sale']:
            if can(current_user,name): related.append((name,list(db.session.scalars(select(MODELS[name]).where(MODELS[name].patient_id==id).limit(50)))))
        visits=select(Visit.id).where(Visit.patient_id==id)
        for name in ['lab_order','ultrasound_order']:
            if can(current_user,name): related.append((name,list(db.session.scalars(select(MODELS[name]).where(MODELS[name].visit_id.in_(visits)).limit(50)))))
        if can(current_user,'bill'):
            related.append(('bill',list(db.session.scalars(select(Bill).where(or_(Bill.visit_id.in_(visits),Bill.lab_order_id.in_(select(LabOrder.id).where(LabOrder.visit_id.in_(visits))),Bill.ultrasound_order_id.in_(select(UltrasoundOrder.id).where(UltrasoundOrder.visit_id.in_(visits))),Bill.sale_id.in_(select(PharmacySale.id).where(PharmacySale.patient_id==id)))).limit(50)))))
    for name,m in MODELS.items():
        if name=='audit_event' or not can(current_user,name): continue
        for c in m.__table__.columns:
            if any(fk.column.table.name==entity for fk in c.foreign_keys):
                related.append((name,list(db.session.scalars(select(m).where(c==id).limit(50)))))
    columns=[c.name for c in obj.__table__.columns if c.name not in ['password_hash','request_key']]
    if entity=='visit' and not any(r.name in ['Administrator','Doctor'] for r in current_user.roles): columns=[x for x in columns if x not in ['symptoms','diagnosis','clinical_notes','temperature','blood_pressure','pulse','weight']]
    return render_template('detail.html',entity=entity,obj=obj,columns=columns,related=related)
@web.post('/records/<entity>/<int:id>/action')
@login_required
def action(entity,id):
    allow(entity); obj=row(entity,id); action=request.form.get('action'); actor=current_user.id
    try:
        if action=='approve' and entity in ['expense','salary_payment','stock_movement']:
            if not any(r.name in ['Administrator','Accountant'] for r in current_user.roles): abort(403)
            obj=s.lock(type(obj),id)
            if obj.approved_by: raise s.RuleError('This record is already approved.')
            obj.approved_by=actor; s.audit(obj,'approved',actor)
        elif entity in ['lab_report','ultrasound_report']:
            if action in ['verify','release']:
                if not any(r.name in ['Administrator','Diagnostic Verifier'] for r in current_user.roles): abort(403)
                s.report_transition(type(obj),id,action,actor)
            elif action=='amend':
                allow(entity,True); obj=s.new_report(type(obj),obj.lab_order_id if entity=='lab_report' else obj.ultrasound_order_id,actor,previous=obj,reason=request.form.get('reason'))
            else: abort(400)
        elif entity=='bill' and action=='void':
            if not any(r.name in ['Administrator','Accountant'] for r in current_user.roles): abort(403)
            s.void_bill(id,request.form.get('reason',''),actor)
        else:
            allow(entity,True); obj=s.lock(type(obj),id)
            if entity=='appointment':
                if obj.status not in ['scheduled','checked_in']: raise s.RuleError('Only active appointments can be changed.')
                if action=='check_in': obj.status='checked_in'; obj.check_in_time=utcnow()
                elif action=='cancel' and request.form.get('reason'): obj.status='cancelled'; obj.cancellation_reason=request.form['reason']
                else: raise s.RuleError('Choose a valid action and supply a cancellation reason.')
            elif entity=='specimen':
                transitions={'collect':('pending','collected'),'receive':('collected','received'),'accept':('received','accepted'),'reject':('received','rejected')}
                if action not in transitions or obj.status!=transitions[action][0]: raise s.RuleError('Specimen action is not valid for this state.')
                if action=='reject' and not request.form.get('reason'): raise s.RuleError('A rejection reason is required.')
                obj.status=transitions[action][1]
                if action=='collect': obj.collected_at=utcnow(); obj.collected_by=actor
                if action=='receive': obj.received_at=utcnow(); obj.received_by=actor
                if action=='reject': obj.rejection_reason=request.form['reason']
            elif entity in ['lab_order','ultrasound_order'] and action=='cancel':
                if obj.status!='requested' or not request.form.get('reason'): raise s.RuleError('Only pending orders can be cancelled, with a reason.')
                field=Bill.lab_order_id if entity=='lab_order' else Bill.ultrasound_order_id
                bill=db.session.scalar(select(Bill).where(field==id))
                if bill: s.void_bill(bill.id,request.form['reason'],actor)
                obj.status='cancelled'; obj.cancellation_reason=request.form['reason']
            elif entity=='visit' and action=='complete': obj.status='completed'
            else: abort(400)
            s.audit(obj,action,actor)
        db.session.commit(); flash('Action completed.','success')
    except (s.RuleError,IntegrityError) as e: db.session.rollback(); flash(str(e) if isinstance(e,s.RuleError) else 'The record changed or conflicts with an existing record.','error')
    return redirect(url_for('web.detail',entity=entity,id=obj.id))
@web.route('/pharmacy/sale',methods=['GET','POST'])
@login_required
def sale():
    allow('pharmacy_sale',True)
    if request.method=='POST':
        try:
            lines=[dict(batch_id=b,quantity=q,discount_amount=d or 0,tax_amount=t or 0) for b,q,d,t in zip(request.form.getlist('batch_id'),request.form.getlist('quantity'),request.form.getlist('discount'),request.form.getlist('tax')) if b and q]
            obj=s.post_sale(lines,int(request.form['patient_id']) if request.form.get('patient_id') else None,request.form['request_key'],current_user.id,notes=request.form.get('notes')); db.session.commit(); flash('Sale posted and bill issued.','success'); return redirect(url_for('web.detail',entity='pharmacy_sale',id=obj.id))
        except (s.RuleError,ValueError,IntegrityError) as e: db.session.rollback(); flash(str(e) if not isinstance(e,IntegrityError) else 'Duplicate or invalid sale.','error')
    batches=[]
    for b in db.session.scalars(select(MedicineBatch).where(MedicineBatch.expiry_date>=localday()).order_by(MedicineBatch.expiry_date)):
        m=db.session.get(Medicine,b.medicine_id); qty=s.stock(b.id)
        if qty>0 and m.active: batches.append((b,m,qty))
    return render_template('sale.html',batches=batches,patients=list(db.session.scalars(select(Patient).limit(500))),request_key=request.form.get('request_key') or uuid4().hex)
@web.get('/print/<entity>/<int:id>')
@login_required
def print_record(entity,id):
    if entity not in ['bill','payment','lab_report','ultrasound_report']: abort(404)
    allow(entity); obj=row(entity,id)
    if entity.endswith('report') and obj.status not in ['released','amended']: abort(403)
    results=list(db.session.scalars(select(LabResult).where(LabResult.report_id==id))) if entity=='lab_report' else []
    return render_template('print.html',entity=entity,obj=obj,results=results)
@web.route('/files/<entity>/<int:id>',methods=['GET','POST'])
@login_required
def files(entity,id):
    if entity not in ['lab_report','ultrasound_report','expense']: abort(404)
    allow(entity,request.method=='POST'); obj=row(entity,id); field='receipt_file' if entity=='expense' else 'report_file'
    if request.method=='POST':
        obj=s.lock(type(obj),id)
        if entity.endswith('report') and obj.status!='draft': abort(403)
        upload=request.files.get('file'); data=upload.read() if upload else b''
        if not data or len(data)>5*1024*1024: abort(400,description='Choose a file up to 5 MB.')
        extension='.pdf' if data.startswith(b'%PDF-') else '.png' if data.startswith(b'\x89PNG\r\n\x1a\n') else '.jpg' if data.startswith(b'\xff\xd8\xff') else None
        if not extension: abort(400,description='Only PDF, PNG and JPEG report files are accepted.')
        folder=Path(current_app.config['UPLOAD_FOLDER']); folder.mkdir(parents=True,exist_ok=True); name=uuid4().hex+extension; (folder/name).write_bytes(data)
        setattr(obj,field,name); s.audit(obj,'file attached',current_user.id); db.session.commit(); return redirect(url_for('web.detail',entity=entity,id=id))
    name=getattr(obj,field)
    if not name: abort(404)
    return send_file(Path(current_app.config['UPLOAD_FOLDER'])/name,as_attachment=True,download_name=entity+'-'+str(id)+Path(name).suffix)
@web.get('/api/records/<entity>')
@login_required
def api(entity):
    allow(entity); return jsonify(records=[dict(id=o.id,label=display(o)) for o in db.session.scalars(select(get_model(entity)).limit(20))])
