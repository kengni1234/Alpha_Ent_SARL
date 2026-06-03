"""ALPHA ENT SARL - Portail Client"""
from flask import Blueprint, render_template, redirect, url_for, flash, request, send_file
from flask_login import login_required, current_user
from app import db

client_bp = Blueprint('client', __name__)

def client_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated:
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated

@client_bp.route('/dashboard')
@login_required
def dashboard():
    from models.client import Client
    from models.billing import Facture
    from models.operations import Intervention, AbonnementFTTH
    client = Client.query.filter_by(user_id=current_user.id).first()
    if not client:
        flash('Votre compte client n\'est pas encore configuré.', 'warning')
        return render_template('client/no_client.html')
    factures = Facture.query.filter_by(client_id=client.id).order_by(Facture.date_emission.desc()).limit(5).all()
    abonnements = AbonnementFTTH.query.filter_by(client_id=client.id).all()
    interventions = Intervention.query.filter_by(client_id=client.id).order_by(Intervention.created_at.desc()).limit(5).all()
    return render_template('client/dashboard.html', client=client, factures=factures, abonnements=abonnements, interventions=interventions)

@client_bp.route('/factures')
@login_required
def factures():
    from models.client import Client
    from models.billing import Facture
    client = Client.query.filter_by(user_id=current_user.id).first_or_404()
    factures = Facture.query.filter_by(client_id=client.id).order_by(Facture.date_emission.desc()).all()
    return render_template('client/factures.html', factures=factures, client=client)

@client_bp.route('/support', methods=['GET', 'POST'])
@login_required
def support():
    if request.method == 'POST':
        flash('Votre demande de support a été soumise.', 'success')
    return render_template('client/support.html')
