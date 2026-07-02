import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app'))

from src import create_app, db
from src.models.usuario import Usuario

app = create_app()

with app.app_context():
    db.create_all()

    # Verificar si ya existe
    if not Usuario.query.filter_by(username='admin').first():
        admin = Usuario(
            nombre   = 'Administrador',
            apellido = 'Sistema',
            dni      = '00000000',
            username = 'admin',
            rol      = 'mesa_partes',
            activo   = True
        )
        admin.set_password('admin123')
        db.session.add(admin)

    if not Usuario.query.filter_by(username='personal1').first():
        personal = Usuario(
            nombre   = 'Juan',
            apellido = 'Perez',
            dni      = '12345678',
            username = 'personal1',
            rol      = 'personal',
            activo   = True
        )
        personal.set_password('personal123')
        db.session.add(personal)

    if not Usuario.query.filter_by(username='campo1').first():
        campo = Usuario(
            nombre   = 'Carlos',
            apellido = 'Lopez',
            dni      = '87654321',
            username = 'campo1',
            rol      = 'campo',
            activo   = True
        )
        campo.set_password('campo123')
        db.session.add(campo)

    db.session.commit()
    print("Base de datos creada!")
    print("Usuarios creados:")
    print("  admin      / admin123    -> Mesa de Partes")
    print("  personal1  / personal123 -> Personal")
    print("  campo1     / campo123    -> Salida a Campo")