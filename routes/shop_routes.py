"""ALPHA ENT SARL - Routes Boutique"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from flask_login import login_required

shop_bp = Blueprint('shop', __name__)

@shop_bp.route('/')
@login_required
def index():
    from models.operations import Produit, Categorie
    page = request.args.get('page', 1, type=int)
    categorie_id = request.args.get('categorie', None, type=int)
    q = request.args.get('q', '')
    query = Produit.query.filter_by(est_actif=True)
    if categorie_id:
        query = query.filter_by(categorie_id=categorie_id)
    if q:
        query = query.filter(Produit.nom.ilike(f'%{q}%'))
    produits = query.order_by(Produit.created_at.desc()).paginate(page=page, per_page=24)
    categories = Categorie.query.filter_by(est_active=True, parent_id=None).all()
    return render_template('shop/index.html', produits=produits, categories=categories, q=q)

@shop_bp.route('/commandes')
@login_required
def commandes():
    from models.operations import Commande
    commandes = Commande.query.order_by(Commande.created_at.desc()).all()
    return render_template('shop/commandes.html', commandes=commandes)
