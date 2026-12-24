from app import create_app
from flask_migrate import upgrade
from sqlalchemy import inspect
from app.models import db

def test_fresh_migration_and_repeatable_seed(tmp_path,monkeypatch):
    app=create_app({'TESTING':True,'SECRET_KEY':'migration-test','SQLALCHEMY_DATABASE_URI':'sqlite:///'+str(tmp_path/'fresh.db')})
    with app.app_context():
        upgrade(directory='migrations')
        assert len(inspect(db.engine).get_table_names())==28
    monkeypatch.setenv('DEMO_PASSWORD','Demo-Aura-2026!')
    runner=app.test_cli_runner()
    first=runner.invoke(args=['seed']); assert first.exit_code==0,first.output
    second=runner.invoke(args=['seed']); assert second.exit_code==0 and 'skipped' in second.output
