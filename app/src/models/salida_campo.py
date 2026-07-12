from src import db

class SalidaCampo(db.Model):
    __tablename__ = 'salidas_campo'

    id             = db.Column(db.Integer, primary_key=True)
    usuario_id     = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    registrado_por = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    destino        = db.Column(db.String(200), nullable=False)
    vehiculo       = db.Column(db.String(100), nullable=False)
    hora_salida    = db.Column(db.Time,  nullable=False)
    hora_retorno   = db.Column(db.Time,  nullable=True)
    fecha          = db.Column(db.Date,  nullable=False)
    observacion    = db.Column(db.String(300), nullable=True)
    creado_en      = db.Column(db.DateTime, default=db.func.now())

    # NUEVO: Relaciones con la tabla Usuario para poder acceder a .nombre y .apellido
    usuario = db.relationship('Usuario', foreign_keys=[usuario_id], backref='salidas_campo')
    registrador = db.relationship('Usuario', foreign_keys=[registrado_por])

    def __repr__(self):
        return f'<SalidaCampo {self.usuario_id} - {self.destino}>'