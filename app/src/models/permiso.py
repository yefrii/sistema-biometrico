from src import db

class Permiso(db.Model):
    __tablename__ = 'permisos'

    id            = db.Column(db.Integer, primary_key=True)
    usuario_id    = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    fecha_inicio  = db.Column(db.Date,    nullable=False)
    fecha_fin     = db.Column(db.Date,    nullable=False)
    motivo        = db.Column(db.String(300), nullable=False)
    estado        = db.Column(db.String(20),  default='pendiente')
    aprobado_por  = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=True)
    comentario    = db.Column(db.String(300), nullable=True)
    creado_en     = db.Column(db.DateTime, default=db.func.now())

    # estados posibles: pendiente, aprobado, rechazado

    def __repr__(self):
        return f'<Permiso {self.usuario_id} - {self.estado}>'
