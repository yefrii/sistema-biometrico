from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from functools import wraps
from datetime import date, timedelta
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
    asistencia_hoy = Asistencia.query.filter_by(
        usuario_id=current_user.id, fecha=hoy).first()
    return render_template('personal/dashboard.html', asistencia_hoy=asistencia_hoy)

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

    asistencias = Asistencia.query.filter(
        Asistencia.usuario_id == current_user.id,
        Asistencia.fecha >= primer_dia,
        Asistencia.fecha <= ultimo_dia
    ).all()

    mapa = {a.fecha: a.estado for a in asistencias}
    return render_template('personal/calendario.html',
        hoy=hoy, primer_dia=primer_dia, ultimo_dia=ultimo_dia, mapa=mapa)

@personal_bp.route('/solicitar-permiso', methods=['GET', 'POST'])
@login_required
@solo_personal
def solicitar_permiso():
    if request.method == 'POST':
        permiso = Permiso(
            usuario_id   = current_user.id,
            fecha_inicio = request.form.get('fecha_inicio'),
            fecha_fin    = request.form.get('fecha_fin'),
            motivo       = request.form.get('motivo')
        )
        db.session.add(permiso)
        db.session.commit()
        flash('Permiso solicitado correctamente', 'success')
        return redirect(url_for('personal.dashboard'))
    return render_template('personal/solicitar_permiso.html')
