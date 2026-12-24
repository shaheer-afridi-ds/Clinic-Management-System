"""Additional model invariants for every ORM writer, including commands.
Cross-record transaction rules remain in services.py; SQL constraints provide
independent guards for arithmetic, uniqueness, references and bill source.
"""
from sqlalchemy import event,inspect,select
from sqlalchemy.orm import Session
from .models import *
from .services import RuleError
@event.listens_for(Session,'before_flush')
def enforce(session,flush_context,instances):
    for obj in session.deleted:
        if isinstance(obj,db.Model): raise RuleError('Historical records cannot be deleted. Deactivate or use a controlled status change.')
    for obj in session.dirty:
        state=inspect(obj)
        changed={a.key for a in state.attrs if a.history.has_changes()}
        substantive=changed-{'created_by','updated_by','updated_at','approved_by'}
        if isinstance(obj,(Payment,SalaryPayment,Expense,StockMovement,PharmacySaleItem)) and (substantive-({'receipt_file'} if isinstance(obj,Expense) else set())):
            raise RuleError('Posted financial and stock records are immutable.')
        if isinstance(obj,Bill):
            changed={a.key for a in state.attrs if a.history.has_changes()}
            if changed-{'status','void_reason','created_by','updated_by','updated_at'}: raise RuleError('Issued bill values cannot be overwritten.')
        if isinstance(obj,(LabReport,UltrasoundReport)):
            history=state.attrs.status.history
            old=history.deleted[0] if history.deleted else obj.status
            if old in ['released','amended'] and substantive: raise RuleError('Released reports are immutable; create an amendment.')
        if isinstance(obj,LabTestParameter) and state.attrs.lab_test_id.history.has_changes():
            if session.scalar(select(LabResult.id).where(LabResult.parameter_id==obj.id).limit(1)): raise RuleError('A reported parameter cannot be moved to another test.')
