import os
from pathlib import Path
from flask import Flask, render_template, redirect, url_for, request, jsonify
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from flask_migrate import Migrate
from dotenv import load_dotenv
from .models import db,UserAccount

def create_app(config=None):
    load_dotenv()
    app=Flask(__name__,instance_relative_config=True)
    app.config.update(SECRET_KEY=os.getenv('SECRET_KEY'),SQLALCHEMY_DATABASE_URI=os.getenv('DATABASE_URL'),SQLALCHEMY_TRACK_MODIFICATIONS=False,DEMO_MODE=os.getenv('DEMO_MODE')=='1',UPLOAD_FOLDER=str(Path(os.getenv('UPLOAD_FOLDER','instance/private_uploads')).resolve()),MAX_CONTENT_LENGTH=5*1024*1024,SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SAMESITE='Lax',SESSION_COOKIE_SECURE=os.getenv('SESSION_COOKIE_SECURE')=='1')
    if config: app.config.update(config)
    if not app.config['SECRET_KEY'] or not app.config['SQLALCHEMY_DATABASE_URI']: raise RuntimeError('Set SECRET_KEY and DATABASE_URL in .env. See README.')
    if app.config['SQLALCHEMY_DATABASE_URI'].startswith('mysql'):
        app.config['SQLALCHEMY_ENGINE_OPTIONS']={'isolation_level':'READ COMMITTED','pool_pre_ping':True}
    db.init_app(app); Migrate(app,db); CSRFProtect(app)
    login=LoginManager(app); login.login_view='web.login'; login.session_protection='strong'
    @login.user_loader
    def load(id):
        user=db.session.get(UserAccount,int(id))
        return user if user and user.active else None
    @login.unauthorized_handler
    def unauthorized():
        if request.path.startswith('/api/'): return jsonify(error='Authentication required'),401
        return redirect(url_for('web.login'))
    from . import integrity
    from .routes import web
    app.register_blueprint(web)
    from .seed import seed_command
    app.cli.add_command(seed_command)
    @app.errorhandler(403)
    @app.errorhandler(404)
    @app.errorhandler(400)
    @app.errorhandler(413)
    def error(e): return render_template('error.html',message=e.description,code=e.code),e.code
    @app.errorhandler(500)
    def internal(e):
        db.session.rollback(); return render_template('error.html',message='The request could not be completed. Check the server log.',code=500),500
    return app
