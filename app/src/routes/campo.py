from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from functools import wraps
from datetime import date, datetime # <-- Agregamos datetime aquí
from src import db
from src.models.salida_campo import SalidaCampo
from src.models.usuario import Usuario

campo_bp = Blueprint('campo', __name__, url_prefix='/campo')

def solo_campo(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if current_user.rol != 'campo':
            flash('No tienes permiso para acceder aqui', 'danger')
            return redirect(url_for('auth.index'))
        return f(*args, **kwargs)
    return decorated

@campo_bp.route('/dashboard')
@login_required
@solo_campo
def dashboard():
    hoy = date.today()
    salidas_hoy = SalidaCampo.query.filter_by(fecha=hoy).all()
    return render_template('campo/dashboard.html', salidas_hoy=salidas_hoy)

@campo_bp.route('/registrar', methods=['GET', 'POST'])
@login_required
@solo_campo
def registrar_salida():
    if request.method == 'POST':
        hora_salida_str = request.form.get('hora_salida')
        
        try:
            # Convertimos el texto (ej: '07:00') a un objeto time de Python
            hora_salida_obj = datetime.strptime(hora_salida_str, '%H:%M').time()
        except (ValueError, TypeError):
            # Si hay un error con la hora, le avisamos sin romper el servidor
            flash('Formato de hora inválido. Por favor, revisa la hora ingresada.', 'danger')
            return redirect(url_for('campo.registrar_salida'))

        salida = SalidaCampo(
            usuario_id     = request.form.get('usuario_id'),
            registrado_por = current_user.id,
            destino        = request.form.get('destino'),
            vehiculo       = request.form.get('vehiculo'),
            hora_salida    = hora_salida_obj, # <-- Guardamos el objeto convertido
            fecha          = date.today()
        )
        db.session.add(salida)
        db.session.commit()
        flash('Salida registrada correctamente', 'success')
        return redirect(url_for('campo.dashboard'))
        
    personal = Usuario.query.filter_by(rol='personal', activo=True).all()
    return render_template('campo/registrar_salida.html', personal=personal)