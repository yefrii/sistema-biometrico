# app/insertar_prueba.py
from run import app
from src import db
from src.models.usuario import Usuario
from src.models.asistencia import Asistencia
from datetime import date, time

with app.app_context():
    # 1. Buscamos específicamente al usuario por su número de DNI / Username
    dni_prueba = "73574060"
    usuario = Usuario.query.filter_by(username=dni_prueba).first()
    
    # Si por alguna razón tu sistema guardó el nombre completo como username, usamos esta alternativa:
    if not usuario:
        usuario = Usuario.query.filter(Usuario.username.like("%yeferson%")).first()
    
    if not usuario:
        print(f"❌ Error: No se encontró a ningún usuario con el username '{dni_prueba}' o 'yeferson' en tu base de datos.")
        print("Crea primero el usuario en tu sistema o revisa cómo se guardó su 'username'.")
    else:
        # 2. Definimos la fecha de la prueba: 1 de Julio de 2026
        fecha_prueba = date(2026, 7, 1)
        
        # Verificamos si ya existe para no duplicar el registro
        existe = Asistencia.query.filter_by(usuario_id=usuario.id, fecha=fecha_prueba).first()
        
        if not existe:
            # 3. Creamos el registro de asistencia falso conectado al ID de Yeferson
            nueva_asistencia = Asistencia(
                usuario_id=usuario.id,
                fecha=fecha_prueba,
                hora_entrada=time(8, 0, 0),   # 08:00 AM
                hora_salida=time(17, 0, 0),  # 05:00 PM
                estado="Asistió"              # Verifica si tu sistema usa "Asistió" o "Presente"
            )
            db.session.add(nueva_asistencia)
            db.session.commit()
            print(f"✅ ¡Éxito! Se registró la asistencia del 1 de Julio de 2026 para: {usuario.username} (ID: {usuario.id})")
        else:
            print(f"⚠️ El usuario {usuario.username} ya tiene una asistencia registrada el 1 de Julio de 2026.")