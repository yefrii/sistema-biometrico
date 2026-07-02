from src import db

class Asistencia(db.Model):
    __tablename__ = 'asistencias'

    id         = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    fecha      = db.Column(db.Date,    nullable=False)
    estado     = db.Column(db.String(20), nullable=False)
    hora_entrada  = db.Column(db.Time, nullable=True)
    hora_salida   = db.Column(db.Time, nullable=True)
    observacion   = db.Column(db.String(200), nullable=True)
    registrado_en = db.Column(db.DateTime, default=db.func.now())

    # estados posibles: asistio, falta, campo, permiso

    def __repr__(self):
        return f'<Asistencia {self.usuario_id} - {self.fecha} - {self.estado}>'
