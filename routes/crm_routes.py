"""ALPHA ENT SARL - Routes CRM"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app import db

crm_bp = Blueprint('crm', __name__)

@crm_bp.route('/')
@login_required
def index():
    from models.client import Client, Pipeline
    from models.user import User
    q = request.args.get('q', '')
    status = request.args.get('status', '')
    page = request.args.get('page', 1, type=int)
    query = Client.query
    if q:
        query = query.filter(Client.nom.ilike(f'%{q}%') | Client.email.ilike(f'%{q}%') | Client.telephone.ilike(f'%{q}%'))
    if status:
        query = query.filter(Client.status == status)
    clients = query.order_by(Client.created_at.desc()).paginate(page=page, per_page=25)
    stats = {
        'total': Client.query.count(),
        'prospects': Client.query.filter_by(status='prospect').count(),
        'actifs': Client.query.filter_by(status='actif').count(),
    }
    return render_template('crm/index.html', clients=clients, stats=stats, q=q, status=status)

@crm_bp.route('/client/create', methods=['GET', 'POST'])
@login_required
def create_client():
    from models.client import Client
    if request.method == 'POST':
        from services.numbering import generate_client_code
        client = Client(
            code=generate_client_code(),
            nom=request.form['nom'],
            prenom=request.form.get('prenom'),
            email=request.form.get('email'),
            telephone=request.form.get('telephone'),
            type=request.form.get('type', 'particulier'),
            status='prospect',
            commercial_id=current_user.id,
            ville=request.form.get('ville'),
            adresse=request.form.get('adresse'),
        )
        db.session.add(client)
        db.session.commit()
        flash(f'Client {client.nom_complet} créé avec succès.', 'success')
        return redirect(url_for('crm.view_client', client_id=client.id))
    return render_template('crm/create_client.html')

@crm_bp.route('/client/<int:client_id>')
@login_required
def view_client(client_id):
    from models.client import Client, CRMNote, RendezVous
    client = Client.query.get_or_404(client_id)
    notes = CRMNote.query.filter_by(client_id=client_id).order_by(CRMNote.date_contact.desc()).all()
    rdvs = RendezVous.query.filter_by(client_id=client_id).order_by(RendezVous.date_debut.desc()).all()
    return render_template('crm/view_client.html', client=client, notes=notes, rdvs=rdvs)

@crm_bp.route('/pipeline')
@login_required
def pipeline():
    from models.client import Pipeline
    opportunites = Pipeline.query.order_by(Pipeline.created_at.desc()).all()
    etapes = ['prospection', 'qualification', 'proposition', 'negociation', 'gagne', 'perdu']
    return render_template('crm/pipeline.html', opportunites=opportunites, etapes=etapes)
