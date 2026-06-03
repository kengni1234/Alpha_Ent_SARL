"""ALPHA ENT SARL - Routes FTTH"""
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from app import db

ftth_bp = Blueprint('ftth', __name__)

@ftth_bp.route('/')
@login_required
def index():
    from models.operations import AbonnementFTTH, PlanFTTH, ZoneFTTH
    page = request.args.get('page', 1, type=int)
    statut = request.args.get('statut', '')
    query = AbonnementFTTH.query
    if statut:
        query = query.filter(AbonnementFTTH.statut == statut)
    abonnements = query.order_by(AbonnementFTTH.created_at.desc()).paginate(page=page, per_page=25)
    stats = {
        'total': AbonnementFTTH.query.count(),
        'actifs': AbonnementFTTH.query.filter_by(statut='actif').count(),
        'suspendus': AbonnementFTTH.query.filter_by(statut='suspendu').count(),
    }
    return render_template('ftth/index.html', abonnements=abonnements, stats=stats, statut=statut)

@ftth_bp.route('/plans')
@login_required
def plans():
    from models.operations import PlanFTTH
    plans = PlanFTTH.query.all()
    return render_template('ftth/plans.html', plans=plans)

@ftth_bp.route('/zones')
@login_required
def zones():
    from models.operations import ZoneFTTH
    zones = ZoneFTTH.query.all()
    return render_template('ftth/zones.html', zones=zones)
