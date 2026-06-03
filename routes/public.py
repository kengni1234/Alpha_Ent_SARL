"""
ALPHA ENT SARL - Routes publiques (site vitrine)
"""
from flask import Blueprint, render_template, request, flash, redirect, url_for
from app import db

public_bp = Blueprint('public', __name__)

@public_bp.route('/')
def index():
    return render_template('public/index.html')

@public_bp.route('/services')
def services():
    return render_template('public/services.html')

@public_bp.route('/boutique')
def boutique():
    from models.operations import Produit, Categorie
    categories = Categorie.query.filter_by(est_active=True, parent_id=None).all()
    produits = Produit.query.filter_by(est_actif=True).limit(12).all()
    return render_template('public/boutique.html', categories=categories, produits=produits)

@public_bp.route('/ftth')
def ftth_public():
    from models.operations import PlanFTTH
    plans = PlanFTTH.query.filter_by(est_actif=True).all()
    return render_template('public/ftth.html', plans=plans)

@public_bp.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        flash('Votre message a été envoyé. Nous vous répondrons dans les plus brefs délais.', 'success')
        return redirect(url_for('public.contact'))
    return render_template('public/contact.html')

@public_bp.route('/devis', methods=['GET', 'POST'])
def devis():
    if request.method == 'POST':
        flash('Demande de devis reçue. Notre équipe vous contactera sous 24h.', 'success')
        return redirect(url_for('public.devis'))
    return render_template('public/devis.html')

@public_bp.route('/blog')
def blog():
    return render_template('public/blog.html')

@public_bp.route('/faq')
def faq():
    return render_template('public/faq.html')

@public_bp.route('/assistance')
def assistance():
    return render_template('public/assistance.html')
