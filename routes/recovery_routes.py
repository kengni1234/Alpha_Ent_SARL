"""ALPHA ENT SARL - Routes Recouvrement"""
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from app import db
from datetime import date, timedelta

recovery_bp = Blueprint('recovery', __name__)

@recovery_bp.route('/')
@login_required
def index():
    from models.billing import Facture, Relance
    from sqlalchemy import func
    today = date.today()
    factures_impayees = Facture.query.filter(
        Facture.statut.in_(['emise', 'partiel'])
    ).order_by(Facture.date_echeance.asc()).all()
    alertes_7j = [f for f in factures_impayees if f.date_echeance and 0 < (today - f.date_echeance).days <= 7]
    alertes_15j = [f for f in factures_impayees if f.date_echeance and 7 < (today - f.date_echeance).days <= 15]
    alertes_30j = [f for f in factures_impayees if f.date_echeance and 15 < (today - f.date_echeance).days <= 30]
    alertes_plus = [f for f in factures_impayees if f.date_echeance and (today - f.date_echeance).days > 30]
    total_impaye = sum(f.montant_restant for f in factures_impayees)
    return render_template('recovery/index.html',
        factures_impayees=factures_impayees,
        alertes_7j=alertes_7j, alertes_15j=alertes_15j,
        alertes_30j=alertes_30j, alertes_plus=alertes_plus,
        total_impaye=total_impaye
    )

@recovery_bp.route('/relance/<int:facture_id>', methods=['POST'])
@login_required
def envoyer_relance(facture_id):
    from models.billing import Facture, Relance
    from flask_login import current_user
    facture = Facture.query.get_or_404(facture_id)
    type_relance = request.form.get('type', 'email')
    relance = Relance(facture_id=facture.id, type=type_relance,
                      contenu=f'Relance {type_relance} pour facture {facture.numero}',
                      envoye_par_id=current_user.id)
    db.session.add(relance)
    db.session.commit()
    flash(f'Relance {type_relance} envoyée pour la facture {facture.numero}.', 'success')
    return redirect(url_for('recovery.index'))
