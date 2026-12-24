"""Run only with TEST_DATABASE_URL pointing to disposable MySQL aura_test."""
import os
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import uuid4
from datetime import date,timedelta
import pytest
from sqlalchemy import select,func
from app.models import *
from app import services as s
pytestmark=pytest.mark.skipif(not os.getenv('TEST_DATABASE_URL','').startswith('mysql'),reason='Requires MySQL TEST_DATABASE_URL /aura_test')

def test_concurrent_payments(app):
    with app.app_context():
        visit=s.visit(dict(patient_id=1,doctor_id=1,consultation_fee=100),1); db.session.flush()
        bill=db.session.scalar(select(Bill).where(Bill.visit_id==visit.id)); id=bill.id; db.session.commit()
    barrier=Barrier(2)
    def pay():
        with app.app_context():
            barrier.wait()
            try: s.collect(id,80,'cash',uuid4().hex,1); db.session.commit(); return True
            except s.RuleError: db.session.rollback(); return False
    with ThreadPoolExecutor(max_workers=2) as pool: results=list(pool.map(lambda _:pay(),range(2)))
    assert sorted(results)==[False,True]
    with app.app_context(): assert s.paid(id)==80

def test_concurrent_sales_and_retry(app):
    with app.app_context():
        b=MedicineBatch(medicine_id=1,batch_number=uuid4().hex,expiry_date=date.today()+timedelta(days=30)); db.session.add(b); db.session.flush(); id=b.id; s.adjust(id,3,'Concurrency fixture',1); db.session.commit()
    barrier=Barrier(2)
    def sell():
        with app.app_context():
            barrier.wait()
            try: s.post_sale([dict(batch_id=id,quantity=2)],1,uuid4().hex,1); db.session.commit(); return True
            except s.RuleError: db.session.rollback(); return False
    with ThreadPoolExecutor(max_workers=2) as pool: results=list(pool.map(lambda _:sell(),range(2)))
    assert sorted(results)==[False,True]
    with app.app_context(): assert s.stock(id)==1
