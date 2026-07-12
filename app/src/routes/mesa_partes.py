from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from functools import wraps
from src import db
from src.models.usuario import Usuario
from src.models.asistencia import Asistencia
from src.models.permiso import Permiso

mesa_bp = Blueprint('mesa', __name__, url_prefix='/mesa')

def solo_mesa(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if current_user.rol != 'mesa_partes':
            flash('No tienes permiso para acceder aqui', 'danger')
            return redirect(url_for('auth.index'))
        return f(*args, **kwargs)
    return decorated

@mesa_bp.route('/dashboard')
@login_required
@solo_mesa
def dashboard():
    total_personal = Usuario.query.filter_by(rol='personal', activo=True).count()
    permisos_pendientes = Permiso.query.filter_by(estado='pendiente').count()
    return render_template('mesa_partes/dashboard.html',
        total_personal=total_personal,
        permisos_pendientes=permisos_pendientes)

@mesa_bp.route('/usuarios')
@login_required
@solo_mesa
def usuarios():
    lista = Usuario.query.filter_by(activo=True).all()
    return render_template('mesa_partes/usuarios.html', usuarios=lista)

@mesa_bp.route('/usuarios/nuevo', methods=['GET', 'POST'])
@login_required
@solo_mesa
def nuevo_usuario():
    if request.method == 'POST':
        dni_ingresado = request.form.get('dni')
        username_ingresado = request.form.get('username')

        # 1. Validar si el DNI ya existe en la base de datos
        usuario_existente_dni = Usuario.query.filter_by(dni=dni_ingresado).first()
        if usuario_existente_dni:
            flash(f'Error: El DNI {dni_ingresado} ya está registrado. Por favor, verifica los datos.', 'danger')
            return redirect(url_for('mesa.usuarios'))

        # 2. Validar si el nombre de usuario (username) ya existe
        usuario_existente_user = Usuario.query.filter_by(username=username_ingresado).first()
        if usuario_existente_user:
            flash(f'Error: El nombre de usuario "{username_ingresado}" ya existe. Por favor, elige otro.', 'danger')
            return redirect(url_for('mesa.usuarios'))

        # 3. Si todo está correcto, creamos el usuario
        usuario = Usuario(
            nombre   = request.form.get('nombre'),
            apellido = request.form.get('apellido'),
            dni      = dni_ingresado,
            username = username_ingresado,
            rol      = request.form.get('rol')
        )
        usuario.set_password(request.form.get('password'))
        db.session.add(usuario)
        db.session.commit()
        flash('Usuario creado correctamente', 'success')
        return redirect(url_for('mesa.usuarios'))
        
    return render_template('mesa_partes/usuarios.html')

@mesa_bp.route('/permisos')
@login_required
@solo_mesa
def permisos():
    lista = Permiso.query.order_by(Permiso.creado_en.desc()).all()
    return render_template('mesa_partes/reportes.html', permisos=lista)

@mesa_bp.route('/permisos/<int:id>/<accion>')
@login_required
@solo_mesa
def gestionar_permiso(id, accion):
    permiso = Permiso.query.get_or_404(id)
    if accion == 'aprobar':
        permiso.estado = 'aprobado'
        permiso.aprobado_por = current_user.id
        flash('Permiso aprobado', 'success')
    elif accion == 'rechazar':
        permiso.estado = 'rechazado'
        permiso.aprobado_por = current_user.id
        flash('Permiso rechazado', 'warning')
    db.session.commit()
    return redirect(url_for('mesa.permisos'))