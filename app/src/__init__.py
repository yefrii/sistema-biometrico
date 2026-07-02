from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import Config

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Debes iniciar sesion primero.'

def create_app():
    app = Flask(__name__, template_folder='templates', static_folder='static')
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)

    from src.routes.auth import auth_bp
    from src.routes.mesa_partes import mesa_bp
    from src.routes.personal import personal_bp
    from src.routes.campo import campo_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(mesa_bp)
    app.register_blueprint(personal_bp)
    app.register_blueprint(campo_bp)

    with app.app_context():
        db.create_all()

    return app