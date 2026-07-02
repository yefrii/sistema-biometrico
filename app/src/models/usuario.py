from src import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

@login_manager.user_loader
def load_user(user_id):
    return Usuario.query.get(int(user_id))

class Usuario(UserMixin, db.Model):
    __tablename__ = 'usuarios'

    id            = db.Column(db.Integer, primary_key=True)
    nombre        = db.Column(db.String(100), nullable=False)
    apellido      = db.Column(db.String(100), nullable=False)
    dni           = db.Column(db.String(20),  unique=True, nullable=False)
    username      = db.Column(db.String(50),  unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    rol           = db.Column(db.String(20),  nullable=False)
    activo        = db.Column(db.Boolean, default=True)
    creado_en     = db.Column(db.DateTime, default=db.func.now())

    asistencias = db.relationship('Asistencia', backref='usuario', lazy=True)
    permisos    = db.relationship('Permiso', foreign_keys='Permiso.usuario_id', backref='usuario', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash,password)

    def __repr__(self):
        return f'<Usuario {self.username} - {self.rol}>'