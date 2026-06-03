"""ALPHA ENT SARL - API REST v1"""
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, create_access_token, get_jwt_identity
from app import db

api_bp = Blueprint('api', __name__)

@api_bp.route('/auth/token', methods=['POST'])
def get_token():
    from models.user import User
    data = request.get_json()
    user = User.query.filter_by(username=data.get('username')).first()
    if user and user.check_password(data.get('password', '')):
        token = create_access_token(identity=user.id)
        return jsonify({'access_token': token, 'user': {'id': user.id, 'username': user.username, 'role': user.role.name if user.role else None}})
    return jsonify({'error': 'Identifiants invalides'}), 401

@api_bp.route('/clients', methods=['GET'])
@jwt_required()
def api_clients():
    from models.client import Client
    clients = Client.query.limit(100).all()
    return jsonify([{'id': c.id, 'code': c.code, 'nom': c.nom_complet, 'email': c.email, 'statut': c.status.value if c.status else None} for c in clients])

@api_bp.route('/interventions', methods=['GET'])
@jwt_required()
def api_interventions():
    from models.operations import Intervention
    inters = Intervention.query.limit(100).all()
    return jsonify([{'id': i.id, 'numero': i.numero, 'titre': i.titre, 'statut': i.statut} for i in inters])

@api_bp.route('/dashboard/kpi', methods=['GET'])
@jwt_required()
def api_dashboard_kpi():
    from models.client import Client
    from models.billing import Facture
    return jsonify({
        'total_clients': Client.query.count(),
        'factures_impayees': Facture.query.filter(Facture.statut.in_(['emise', 'partiel'])).count(),
    })
