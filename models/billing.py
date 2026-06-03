"""
ALPHA ENT SARL - Modèles Facturation
"""
from app import db
from datetime import datetime, date
from decimal import Decimal
import enum


class Devis(db.Model):
    __tablename__ = 'devis'
    id = db.Column(db.Integer, primary_key=True)
    numero = db.Column(db.String(20), unique=True, nullable=False)
    client_id = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable=False)
    commercial_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    commercial = db.relationship('User')
    date_emission = db.Column(db.Date, default=date.today)
    date_validite = db.Column(db.Date)
    statut = db.Column(db.String(20), default='brouillon')
    # brouillon, envoye, accepte, refuse, expire, converti
    objet = db.Column(db.String(200))
    introduction = db.Column(db.Text)
    conclusion = db.Column(db.Text)
    conditions = db.Column(db.Text)
    taux_tva = db.Column(db.Numeric(5, 2), default=Decimal('19.25'))
    taux_air = db.Column(db.Numeric(5, 2), default=Decimal('2.0'))
    remise_globale = db.Column(db.Numeric(5, 2), default=0)
    montant_ht = db.Column(db.Numeric(15, 2), default=0)
    montant_tva = db.Column(db.Numeric(15, 2), default=0)
    montant_air = db.Column(db.Numeric(15, 2), default=0)
    montant_ttc = db.Column(db.Numeric(15, 2), default=0)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    lignes = db.relationship('LigneDevis', backref='devis', lazy='dynamic', cascade='all, delete-orphan')


class LigneDevis(db.Model):
    __tablename__ = 'lignes_devis'
    id = db.Column(db.Integer, primary_key=True)
    devis_id = db.Column(db.Integer, db.ForeignKey('devis.id'), nullable=False)
    description = db.Column(db.Text, nullable=False)
    quantite = db.Column(db.Numeric(10, 2), default=1)
    unite = db.Column(db.String(20), default='forfait')
    prix_unitaire = db.Column(db.Numeric(15, 2), default=0)
    remise = db.Column(db.Numeric(5, 2), default=0)
    montant_ht = db.Column(db.Numeric(15, 2), default=0)
    ordre = db.Column(db.Integer, default=0)


class Facture(db.Model):
    __tablename__ = 'factures'
    id = db.Column(db.Integer, primary_key=True)
    numero = db.Column(db.String(20), unique=True, nullable=False)
    type = db.Column(db.String(20), default='facture')  # facture, avoir, proforma
    client_id = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable=False)
    devis_id = db.Column(db.Integer, db.ForeignKey('devis.id'), nullable=True)
    devis = db.relationship('Devis')
    commercial_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    commercial = db.relationship('User')
    date_emission = db.Column(db.Date, default=date.today)
    date_echeance = db.Column(db.Date)
    statut = db.Column(db.String(20), default='brouillon')
    # brouillon, emise, partiel, payee, annulee, avoir_emis
    objet = db.Column(db.String(200))
    taux_tva = db.Column(db.Numeric(5, 2), default=Decimal('19.25'))
    taux_air = db.Column(db.Numeric(5, 2), default=Decimal('2.0'))
    remise_globale = db.Column(db.Numeric(5, 2), default=0)
    montant_ht = db.Column(db.Numeric(15, 2), default=0)
    montant_tva = db.Column(db.Numeric(15, 2), default=0)
    montant_air = db.Column(db.Numeric(15, 2), default=0)
    montant_ttc = db.Column(db.Numeric(15, 2), default=0)
    montant_paye = db.Column(db.Numeric(15, 2), default=0)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    lignes = db.relationship('LigneFacture', backref='facture', lazy='dynamic', cascade='all, delete-orphan')
    paiements = db.relationship('Paiement', backref='facture', lazy='dynamic')
    relances = db.relationship('Relance', backref='facture', lazy='dynamic')

    @property
    def montant_restant(self):
        return float(self.montant_ttc) - float(self.montant_paye)

    @property
    def jours_retard(self):
        if self.date_echeance and self.statut in ['emise', 'partiel']:
            delta = date.today() - self.date_echeance
            return max(0, delta.days)
        return 0

    @property
    def est_en_retard(self):
        return self.jours_retard > 0


class LigneFacture(db.Model):
    __tablename__ = 'lignes_factures'
    id = db.Column(db.Integer, primary_key=True)
    facture_id = db.Column(db.Integer, db.ForeignKey('factures.id'), nullable=False)
    description = db.Column(db.Text, nullable=False)
    quantite = db.Column(db.Numeric(10, 2), default=1)
    unite = db.Column(db.String(20), default='forfait')
    prix_unitaire = db.Column(db.Numeric(15, 2), default=0)
    remise = db.Column(db.Numeric(5, 2), default=0)
    montant_ht = db.Column(db.Numeric(15, 2), default=0)
    ordre = db.Column(db.Integer, default=0)


class Paiement(db.Model):
    __tablename__ = 'paiements'
    id = db.Column(db.Integer, primary_key=True)
    facture_id = db.Column(db.Integer, db.ForeignKey('factures.id'), nullable=False)
    reference = db.Column(db.String(50), unique=True)
    montant = db.Column(db.Numeric(15, 2), nullable=False)
    mode = db.Column(db.String(50))  # especes, virement, mobile_money, cheque, carte
    date_paiement = db.Column(db.Date, default=date.today)
    notes = db.Column(db.Text)
    enregistre_par_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    enregistre_par = db.relationship('User')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Recu(db.Model):
    __tablename__ = 'recus'
    id = db.Column(db.Integer, primary_key=True)
    numero = db.Column(db.String(20), unique=True, nullable=False)
    paiement_id = db.Column(db.Integer, db.ForeignKey('paiements.id'))
    paiement = db.relationship('Paiement')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Relance(db.Model):
    __tablename__ = 'relances'
    id = db.Column(db.Integer, primary_key=True)
    facture_id = db.Column(db.Integer, db.ForeignKey('factures.id'), nullable=False)
    type = db.Column(db.String(20))  # email, sms, appel, courrier
    contenu = db.Column(db.Text)
    date_envoi = db.Column(db.DateTime, default=datetime.utcnow)
    statut = db.Column(db.String(20), default='envoye')
    envoye_par_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    envoye_par = db.relationship('User')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
