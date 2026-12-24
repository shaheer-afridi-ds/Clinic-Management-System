import os
import pytest
from app import create_app
from app.models import db
from app.seed import seed
@pytest.fixture(scope='session')
def app(tmp_path_factory):
    uri=os.getenv('TEST_DATABASE_URL') or 'sqlite:///'+str(tmp_path_factory.mktemp('db')/'test.db')
    if os.getenv('TEST_DATABASE_URL') and not uri.split('?')[0].endswith('/aura_test'): raise RuntimeError('Use a disposable database named aura_test.')
    app=create_app({'TESTING':True,'SECRET_KEY':'test-only-key','SQLALCHEMY_DATABASE_URI':uri,'WTF_CSRF_ENABLED':False,'DEMO_MODE':True})
    with app.app_context():
        db.drop_all(); db.create_all(); seed('Demo-Aura-2026!')
    yield app
@pytest.fixture
def client(app): return app.test_client()
@pytest.fixture
def context(app):
    with app.app_context():
        yield
        db.session.rollback(); db.session.remove()
