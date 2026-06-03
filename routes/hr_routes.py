"""ALPHA ENT SARL - Routes RH"""
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db

hr_bp = Blueprint('hr', __name__)

@hr_bp.route('/')
@login_required
def index():
    from models.operations import Employe
    employes = Employe.query.all()
    return render_template('hr/index.html', employes=employes)

@hr_bp.route('/presences')
@login_required
def presences():
    from models.operations import Presence
    from datetime import date
    today = date.today()
    presences = Presence.query.filter_by(date=today).all()
    return render_template('hr/presences.html', presences=presences, today=today)

@hr_bp.route('/conges')
@login_required
def conges():
    from models.operations import Conge
    conges = Conge.query.order_by(Conge.created_at.desc()).all()
    return render_template('hr/conges.html', conges=conges)
