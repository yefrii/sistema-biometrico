from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from functools import wraps
from datetime import date, timedelta, datetime
from src import db
from src.models.asistencia import Asistencia
from src.models.permiso import Permiso

personal_bp = Blueprint('personal', __name__, url_prefix='/personal')

def solo_personal(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if current_user.rol != 'personal':
            flash('No tienes permiso para acceder aqui', 'danger')
            return redirect(url_for('auth.index'))
        return f(*args, **kwargs)
    return decorated

@personal_bp.route('/dashboard')
@login_required
@solo_personal
def dashboard():
    hoy = date.today()
    
    # 1. Buscar si asistió hoy
    asistencia_hoy = Asistencia.query.filter_by(
        usuario_id=current_user.id, fecha=hoy).first()
        
    # NUEVO: 2. Traer todo el historial de permisos del usuario (ordenado por fecha de inicio)
    mis_permisos = Permiso.query.filter_by(
        usuario_id=current_user.id
    ).order_by(Permiso.fecha_inicio.desc()).all()

    # Le enviamos la nueva variable "mis_permisos" al HTML
    return render_template('personal/dashboard.html', 
                           asistencia_hoy=asistencia_hoy, 
                           mis_permisos=mis_permisos)

@personal_bp.route('/calendario')
@login_required
@solo_personal
def calendario():
    hoy = date.today()
    primer_dia = hoy.replace(day=1)
    if hoy.month == 12:
        ultimo_dia = hoy.replace(year=hoy.year+1, month=1, day=1) - timedelta(days=1)
    else:
        ultimo_dia = hoy.replace(month=hoy.month+1, day=1) - timedelta(days=1)

    # 1. Traer Asistencias del mes
    asistencias = Asistencia.query.filter(
        Asistencia.usuario_id == current_user.id,
        Asistencia.fecha >= primer_dia,
        Asistencia.fecha <= ultimo_dia
    ).all()

    # Creamos el mapa con las asistencias
    mapa = {a.fecha: a.estado for a in asistencias}

    # NUEVO: 2. Traer Permisos Aprobados que toquen este mes
    permisos = Permiso.query.filter(
        Permiso.usuario_id == current_user.id,
        Permiso.estado.in_(['Aprobado', 'aprobado']), # Filtramos solo los que ya le aprobaron
        Permiso.fecha_inicio <= ultimo_dia,
        Permiso.fecha_fin >= primer_dia
    ).all()

    # NUEVO: 3. Recorremos los permisos y marcamos los días en el mapa del calendario
    for p in permisos:
        # Calculamos cuántos días dura el permiso (ej: de 15 a 17 son 3 días)
        delta = p.fecha_fin - p.fecha_inicio
        for i in range(delta.days + 1):
            dia_permiso = p.fecha_inicio + timedelta(days=i)
            # Solo lo agregamos si el día cae dentro del mes que estamos mirando
            if primer_dia <= dia_permiso <= ultimo_dia:
                mapa[dia_permiso] = 'Permiso'

    return render_template('personal/calendario.html',
        hoy=hoy, primer_dia=primer_dia, ultimo_dia=ultimo_dia, mapa=mapa)

@personal_bp.route('/solicitar-permiso', methods=['GET', 'POST'])
@login_required
@solo_personal
def solicitar_permiso():
    if request.method == 'POST':
        fecha_inicio_str = request.form.get('fecha_inicio')
        fecha_fin_str = request.form.get('fecha_fin')
        motivo = request.form.get('motivo')
        
        if not fecha_inicio_str or not fecha_fin_str:
            flash('Por favor, completa todas las fechas requeridas.', 'danger')
            return render_template('personal/solicitar_permiso.html')

        try:
            fecha_inicio_obj = datetime.strptime(fecha_inicio_str, '%Y-%m-%d').date()
            fecha_fin_obj = datetime.strptime(fecha_fin_str, '%Y-%m-%d').date()
            
            permiso = Permiso(
                usuario_id   = current_user.id,
                fecha_inicio = fecha_inicio_obj,
                fecha_fin    = fecha_fin_obj,
                motivo       = motivo,
                estado       = 'Pendiente'  # Aseguramos que empiece como Pendiente
            )
            
            db.session.add(permiso)
            db.session.commit()
            flash('Permiso solicitado correctamente', 'success')
            return redirect(url_for('personal.dashboard'))
            
        except ValueError:
            flash('Formato de fecha inválido. Inténtalo de nuevo.', 'danger')
            return render_template('personal/solicitar_permiso.html')
            
    return render_template('personal/solicitar_permiso.html')