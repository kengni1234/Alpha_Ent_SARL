"""
ALPHA ENT SARL - Modèles Client et CRM
"""
from app import db
from datetime import datetime
import enum


class ClientType(enum.Enum):
    PARTICULIER = 'particulier'
    ENTREPRISE = 'entreprise'
    ADMINISTRATION = 'administration'


class ClientStatus(enum.Enum):
    PROSPECT = 'prospect'
    ACTIF = 'actif'
    INACTIF = 'inactif'
    SUSPENDU = 'suspendu'
    ARCHIVE = 'archive'


class Client(db.Model):
    __tablename__ = 'clients'
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False)
    type = db.Column(db.Enum(ClientType), default=ClientType.PARTICULIER)
    status = db.Column(db.Enum(ClientStatus), default=ClientStatus.PROSPECT)

    # Identité
    civilite = db.Column(db.String(10))  # M., Mme, Dr, etc.
    nom = db.Column(db.String(100), nullable=False)
    prenom = db.Column(db.String(100))
    raison_sociale = db.Column(db.String(200))
    numero_contribuable = db.Column(db.String(50))
    registre_commerce = db.Column(db.String(50))

    # Contact
    email = db.Column(db.String(120), index=True)
    telephone = db.Column(db.String(20))
    telephone2 = db.Column(db.String(20))
    whatsapp = db.Column(db.String(20))

    # Adresse
    adresse = db.Column(db.Text)
    quartier = db.Column(db.String(100))
    ville = db.Column(db.String(100))
    region = db.Column(db.String(100))
    pays = db.Column(db.String(100), default='Cameroun')

    # Coordonnées GPS
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)

    # CRM
    source = db.Column(db.String(50))  # web, recommandation, publicité, etc.
    commercial_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    commercial = db.relationship('User', foreign_keys=[commercial_id])
    notes = db.Column(db.Text)
    score = db.Column(db.Integer, default=0)  # Score de fidélité

    # Compte portail
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    user = db.relationship('User', foreign_keys=[user_id])

    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relations
    contacts = db.relationship('Contact', backref='client', lazy='dynamic', cascade='all, delete-orphan')
    notes_crm = db.relationship('CRMNote', backref='client', lazy='dynamic', cascade='all, delete-orphan')
    rendez_vous = db.relationship('RendezVous', backref='client', lazy='dynamic')
    factures = db.relationship('Facture', backref='client', lazy='dynamic')
    interventions = db.relationship('Intervention', backref='client', lazy='dynamic')
    abonnements = db.relationship('AbonnementFTTH', backref='client', lazy='dynamic')
    commandes = db.relationship('Commande', backref='client', lazy='dynamic')

    @property
    def nom_complet(self):
        if self.type == ClientType.ENTREPRISE:
            return self.raison_sociale or f"{self.nom} {self.prenom or ''}".strip()
        return f"{self.civilite or ''} {self.nom} {self.prenom or ''}".strip()

    @property
    def solde_du(self):
        total = sum(f.montant_restant for f in self.factures if f.statut in ['emise', 'partiel'])
        return total

    def __repr__(self):
        return f'<Client {self.code} - {self.nom_complet}>'


class Contact(db.Model):
    """Contacts supplémentaires d'un client entreprise"""
    __tablename__ = 'contacts'
    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable=False)
    nom = db.Column(db.String(100), nullable=False)
    prenom = db.Column(db.String(100))
    fonction = db.Column(db.String(100))
    email = db.Column(db.String(120))
    telephone = db.Column(db.String(20))
    is_principal = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class CRMNote(db.Model):
    __tablename__ = 'crm_notes'
    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    auteur = db.relationship('User')
    type = db.Column(db.String(50))  # appel, email, visite, reunion, etc.
    sujet = db.Column(db.String(200))
    contenu = db.Column(db.Text, nullable=False)
    date_contact = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class RendezVous(db.Model):
    __tablename__ = 'rendez_vous'
    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey('clients.id'))
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    commercial = db.relationship('User')
    titre = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    date_debut = db.Column(db.DateTime, nullable=False)
    date_fin = db.Column(db.DateTime)
    lieu = db.Column(db.String(200))
    statut = db.Column(db.String(20), default='planifie')  # planifie, confirme, effectue, annule
    rappel_envoye = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Pipeline(db.Model):
    """Pipeline commercial (opportunités)"""
    __tablename__ = 'pipeline'
    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable=False)
    commercial_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    commercial = db.relationship('User')
    titre = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    montant_estime = db.Column(db.Numeric(15, 2), default=0)
    probabilite = db.Column(db.Integer, default=50)  # %
    etape = db.Column(db.String(50), default='prospection')
    # etapes: prospection, qualification, proposition, negociation, gagne, perdu
    date_cloture_prevue = db.Column(db.Date)
    motif_perte = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
