"""ALPHA ENT SARL - Routes Interventions"""
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from datetime import datetime

intervention_bp = Blueprint('interventions', __name__)

@intervention_bp.route('/')
@login_required
def index():
    from models.operations import Intervention
    page = request.args.get('page', 1, type=int)
    statut = request.args.get('statut', '')
    query = Intervention.query
    if not current_user.is_admin():
        query = query.filter_by(technicien_id=current_user.id)
    if statut:
        query = query.filter(Intervention.statut == statut)
    interventions = query.order_by(Intervention.date_planifiee.desc()).paginate(page=page, per_page=25)
    return render_template('interventions/index.html', interventions=interventions, statut=statut)

@intervention_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    from models.operations import Intervention
    from models.client import Client
    from models.user import User
    if request.method == 'POST':
        from services.numbering import generate_intervention_number
        inter = Intervention(
            numero=generate_intervention_number(),
            client_id=request.form['client_id'],
            technicien_id=request.form.get('technicien_id', current_user.id),
            type=request.form['type'],
            titre=request.form['titre'],
            description=request.form.get('description'),
            date_planifiee=datetime.strptime(request.form['date_planifiee'], '%Y-%m-%dT%H:%M') if request.form.get('date_planifiee') else None,
            statut='planifie',
            priorite=request.form.get('priorite', 'normale'),
            lieu=request.form.get('lieu'),
        )
        db.session.add(inter)
        db.session.commit()
        flash('Intervention créée avec succès.', 'success')
        return redirect(url_for('interventions.view', inter_id=inter.id))
    clients = Client.query.filter_by(status='actif').order_by(Client.nom).all()
    techniciens = User.query.join(User.role).filter(User.role.has(name='technicien')).all()
    return render_template('interventions/create.html', clients=clients, techniciens=techniciens)

@intervention_bp.route('/<int:inter_id>')
@login_required
def view(inter_id):
    from models.operations import Intervention
    inter = Intervention.query.get_or_404(inter_id)
    return render_template('interventions/view.html', inter=inter)

@intervention_bp.route('/<int:inter_id>/rapport', methods=['GET', 'POST'])
@login_required
def rapport_journalier(inter_id):
    from models.operations import RapportJournalier
    from datetime import date
    if request.method == 'POST':
        rapport = RapportJournalier(
            user_id=current_user.id,
            date=date.today(),
            activites_realisees=request.form['activites_realisees'],
            temps_passe=request.form.get('temps_passe'),
            resultats_obtenus=request.form.get('resultats_obtenus'),
            difficultes=request.form.get('difficultes'),
            recommandations=request.form.get('recommandations'),
        )
        db.session.add(rapport)
        db.session.commit()
        flash('Rapport journalier soumis avec succès.', 'success')
        return redirect(url_for('interventions.index'))
    return render_template('interventions/rapport.html')
