"""
ALPHA ENT SARL - Routes Admin & Tableau de Bord Exécutif
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from functools import wraps
from datetime import datetime, date, timedelta
from sqlalchemy import func
from app import db

admin_bp = Blueprint('admin', __name__)


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin():
            flash('Accès réservé aux administrateurs.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if not current_user.is_authenticated or not current_user.has_role(*roles):
                flash('Accès non autorisé.', 'danger')
                return redirect(url_for('auth.login'))
            return f(*args, **kwargs)
        return decorated
    return decorator


@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    from models.client import Client
    from models.billing import Facture, Paiement
    from models.operations import Intervention, AbonnementFTTH, Commande

    today = date.today()
    month_start = today.replace(day=1)
    prev_month_start = (month_start - timedelta(days=1)).replace(day=1)

    # KPI principaux
    kpi = {
        'total_clients': Client.query.filter(Client.status == 'actif').count(),
        'nouveaux_clients_mois': Client.query.filter(
            func.date(Client.created_at) >= month_start
        ).count(),

        'ca_mois': db.session.query(func.sum(Paiement.montant)).filter(
            Paiement.date_paiement >= month_start
        ).scalar() or 0,

        'ca_mois_prec': db.session.query(func.sum(Paiement.montant)).filter(
            Paiement.date_paiement >= prev_month_start,
            Paiement.date_paiement < month_start
        ).scalar() or 0,

        'factures_impayees': Facture.query.filter(
            Facture.statut.in_(['emise', 'partiel'])
        ).count(),

        'montant_impaye': db.session.query(
            func.sum(Facture.montant_ttc - Facture.montant_paye)
        ).filter(Facture.statut.in_(['emise', 'partiel'])).scalar() or 0,

        'interventions_mois': Intervention.query.filter(
            func.date(Intervention.created_at) >= month_start
        ).count(),

        'abonnements_ftth': AbonnementFTTH.query.filter(
            AbonnementFTTH.statut == 'actif'
        ).count(),

        'commandes_mois': Commande.query.filter(
            func.date(Commande.created_at) >= month_start
        ).count(),
    }

    # Calcul taux de recouvrement
    total_facture_mois = db.session.query(func.sum(Facture.montant_ttc)).filter(
        func.date(Facture.date_emission) >= month_start
    ).scalar() or 1
    kpi['taux_recouvrement'] = round((float(kpi['ca_mois']) / float(total_facture_mois)) * 100, 1)

    # Évolution CA sur 6 mois
    ca_evolution = []
    for i in range(5, -1, -1):
        m_start = (today.replace(day=1) - timedelta(days=i*30)).replace(day=1)
        m_end = (m_start + timedelta(days=32)).replace(day=1)
        ca = db.session.query(func.sum(Paiement.montant)).filter(
            Paiement.date_paiement >= m_start,
            Paiement.date_paiement < m_end
        ).scalar() or 0
        ca_evolution.append({'mois': m_start.strftime('%b %Y'), 'ca': float(ca)})

    # Interventions par statut
    from models.operations import Intervention
    interventions_statuts = db.session.query(
        Intervention.statut, func.count(Intervention.id)
    ).group_by(Intervention.statut).all()

    # Dernières activités
    from models.user import ActionLog
    activites_recentes = ActionLog.query.order_by(
        ActionLog.created_at.desc()
    ).limit(10).all()

    # Factures en retard
    factures_retard = Facture.query.filter(
        Facture.statut.in_(['emise', 'partiel']),
        Facture.date_echeance < today
    ).order_by(Facture.date_echeance.asc()).limit(5).all()

    return render_template('admin/dashboard.html',
        kpi=kpi,
        ca_evolution=ca_evolution,
        interventions_statuts=dict(interventions_statuts),
        activites_recentes=activites_recentes,
        factures_retard=factures_retard,
        today=today
    )


@admin_bp.route('/users')
@login_required
@admin_required
def users():
    from models.user import User
    page = request.args.get('page', 1, type=int)
    q = request.args.get('q', '')
    query = User.query
    if q:
        query = query.filter(
            User.username.ilike(f'%{q}%') |
            User.email.ilike(f'%{q}%') |
            User.full_name.ilike(f'%{q}%')
        )
    users = query.order_by(User.created_at.desc()).paginate(page=page, per_page=25)
    from models.user import Role
    roles = Role.query.all()
    return render_template('admin/users.html', users=users, roles=roles, q=q)


@admin_bp.route('/users/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create_user():
    from models.user import User, Role
    if request.method == 'POST':
        user = User(
            username=request.form['username'],
            email=request.form['email'],
            full_name=request.form['full_name'],
            phone=request.form.get('phone'),
            role_id=request.form['role_id'],
            is_active=True
        )
        user.set_password(request.form['password'])
        db.session.add(user)
        db.session.commit()
        flash(f'Utilisateur {user.username} créé avec succès.', 'success')
        return redirect(url_for('admin.users'))
    roles = Role.query.all()
    return render_template('admin/create_user.html', roles=roles)


@admin_bp.route('/users/<int:user_id>/toggle', methods=['POST'])
@login_required
@admin_required
def toggle_user(user_id):
    from models.user import User
    user = User.query.get_or_404(user_id)
    user.is_active = not user.is_active
    db.session.commit()
    status = 'activé' if user.is_active else 'désactivé'
    flash(f'Utilisateur {user.username} {status}.', 'success')
    return redirect(url_for('admin.users'))


@admin_bp.route('/logs')
@login_required
@admin_required
def logs():
    from models.user import ActionLog
    page = request.args.get('page', 1, type=int)
    logs = ActionLog.query.order_by(ActionLog.created_at.desc()).paginate(page=page, per_page=50)
    return render_template('admin/logs.html', logs=logs)


@admin_bp.route('/api/kpi-data')
@login_required
@admin_required
def api_kpi_data():
    """API endpoint pour les graphiques du dashboard"""
    from models.billing import Paiement, Facture
    from models.operations import AbonnementFTTH
    today = date.today()

    # Revenus par source sur 30 jours
    month_start = today.replace(day=1)

    # CA boutique vs FTTH vs services (simulation via notes factures)
    ca_services = db.session.query(func.sum(Paiement.montant)).filter(
        Paiement.date_paiement >= month_start
    ).scalar() or 0

    ftth_revenue = db.session.query(
        func.sum(AbonnementFTTH.plan.has())
    ).scalar() or 0

    return jsonify({
        'ca_services': float(ca_services),
        'ftth_revenue': float(ftth_revenue),
        'status': 'ok'
    })
