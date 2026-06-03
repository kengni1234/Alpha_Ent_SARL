"""
ALPHA ENT SARL - Service de numérotation automatique
"""
from datetime import datetime
from app import db


def generate_client_code():
    from models.client import Client
    last = Client.query.order_by(Client.id.desc()).first()
    num = (last.id + 1) if last else 1
    return f'CLI-{num:05d}'


def generate_facture_number():
    from models.billing import Facture
    year = datetime.now().year
    last = Facture.query.filter(
        Facture.numero.like(f'FAC-{year}-%')
    ).order_by(Facture.id.desc()).first()
    if last:
        seq = int(last.numero.split('-')[-1]) + 1
    else:
        seq = 1
    return f'FAC-{year}-{seq:04d}'


def generate_devis_number():
    from models.billing import Devis
    year = datetime.now().year
    last = Devis.query.filter(
        Devis.numero.like(f'DEV-{year}-%')
    ).order_by(Devis.id.desc()).first()
    if last:
        seq = int(last.numero.split('-')[-1]) + 1
    else:
        seq = 1
    return f'DEV-{year}-{seq:04d}'


def generate_intervention_number():
    from models.operations import Intervention
    year = datetime.now().year
    month = datetime.now().month
    last = Intervention.query.filter(
        Intervention.numero.like(f'INT-{year}{month:02d}-%')
    ).order_by(Intervention.id.desc()).first()
    if last:
        seq = int(last.numero.split('-')[-1]) + 1
    else:
        seq = 1
    return f'INT-{year}{month:02d}-{seq:04d}'


def generate_abonnement_number():
    from models.operations import AbonnementFTTH
    last = AbonnementFTTH.query.order_by(AbonnementFTTH.id.desc()).first()
    num = (last.id + 1) if last else 1
    return f'FTTH-{num:05d}'


def generate_commande_number():
    from models.operations import Commande
    year = datetime.now().year
    last = Commande.query.filter(
        Commande.numero.like(f'CMD-{year}-%')
    ).order_by(Commande.id.desc()).first()
    if last:
        seq = int(last.numero.split('-')[-1]) + 1
    else:
        seq = 1
    return f'CMD-{year}-{seq:04d}'


def generate_paiement_reference():
    from models.billing import Paiement
    last = Paiement.query.order_by(Paiement.id.desc()).first()
    num = (last.id + 1) if last else 1
    ts = datetime.now().strftime('%Y%m%d')
    return f'PAY-{ts}-{num:04d}'
