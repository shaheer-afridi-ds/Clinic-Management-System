from datetime import datetime,date
from decimal import Decimal
from zoneinfo import ZoneInfo
from sqlalchemy import Integer,Numeric,DateTime,Date,Boolean
from .models import db,UserAccount
from .services import RuleError,cash
from .catalog import FIELDS

def parse(model,form,names=None):
    values={}; errors={}
    for name in names or FIELDS.get(model.__tablename__,'').split():
        column=model.__table__.c[name]; value=form.get(name,'').strip()
        try:
            if isinstance(column.type,Boolean): values[name]=value=='1'; continue
            if not value:
                if not column.nullable and column.default is None: raise ValueError('This field is required.')
                continue
            if isinstance(column.type,DateTime): value=datetime.fromisoformat(value).replace(tzinfo=ZoneInfo('Asia/Karachi')).astimezone(ZoneInfo('UTC')).replace(tzinfo=None)
            elif isinstance(column.type,Date): value=date.fromisoformat(value)
            elif isinstance(column.type,Integer): value=int(value)
            elif isinstance(column.type,Numeric): value=cash(value) if column.type.scale==2 else Decimal(value)
            elif getattr(column.type,'length',None) and len(value)>column.type.length: raise ValueError('Value is too long.')
            if column.foreign_keys:
                target=next(iter(column.foreign_keys)).column.table
                if not db.session.execute(db.select(target.c.id).where(target.c.id==value)).first(): raise ValueError('Choose an existing record.')
            if name in ['assigned_technician','assigned_operator','operator']:
                user=db.session.get(UserAccount,value)
                required_role='Lab Technician' if name=='assigned_technician' else 'Ultrasound Operator'
                if not user or not user.active or not any(r.name in [required_role,'Administrator'] for r in user.roles): raise ValueError('Select an active staff account with the appropriate diagnostic role.')
            values[name]=value
        except (ValueError,ArithmeticError) as e: errors[name]=str(e) or 'Enter a valid value.'
    if values.get('email') and ('@' not in values['email'] or ' ' in values['email']): errors['email']='Enter a valid email address.'
    if values.get('study_link') and not values['study_link'].startswith('https://'): errors['study_link']='Use an HTTPS study link.'
    if values.get('date_of_birth',date.min)>date.today(): errors['date_of_birth']='Birth date cannot be in the future.'
    return values,errors
