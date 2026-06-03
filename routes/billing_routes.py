"""ALPHA ENT SARL - Routes Facturation"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file
from flask_login import login_required, current_user
from app import db
from datetime import date

billing_bp = Blueprint('billing', __name__)

@billing_bp.route('/')
@login_required
def index():
    from models.billing import Facture
    page = request.args.get('page', 1, type=int)
    statut = request.args.get('statut', '')
    q = request.args.get('q', '')
    query = Facture.query
    if statut:
        query = query.filter(Facture.statut == statut)
    factures = query.order_by(Facture.date_emission.desc()).paginate(page=page, per_page=25)
    return render_template('billing/index.html', factures=factures, statut=statut, q=q)

@billing_bp.route('/facture/<int:facture_id>')
@login_required
def view_facture(facture_id):
    from models.billing import Facture
    facture = Facture.query.get_or_404(facture_id)
    return render_template('billing/view_facture.html', facture=facture)

@billing_bp.route('/facture/<int:facture_id>/pdf')
@login_required
def pdf_facture(facture_id):
    from models.billing import Facture
    from services.pdf_service import generate_facture_pdf
    facture = Facture.query.get_or_404(facture_id)
    pdf_bytes = generate_facture_pdf(facture)
    from io import BytesIO
    return send_file(BytesIO(pdf_bytes), mimetype='application/pdf',
                     download_name=f'Facture_{facture.numero}.pdf', as_attachment=True)

@billing_bp.route('/devis')
@login_required
def devis_list():
    from models.billing import Devis
    devis = Devis.query.order_by(Devis.date_emission.desc()).all()
    return render_template('billing/devis_list.html', devis=devis)
