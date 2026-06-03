"""
ALPHA ENT SARL - Modèles Interventions, FTTH, RH, Boutique
"""
from app import db
from datetime import datetime, date
from decimal import Decimal


# ===== INTERVENTIONS =====

class Intervention(db.Model):
    __tablename__ = 'interventions'
    id = db.Column(db.Integer, primary_key=True)
    numero = db.Column(db.String(20), unique=True, nullable=False)
    client_id = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable=False)
    technicien_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    technicien = db.relationship('User', foreign_keys=[technicien_id])
    superviseur_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    superviseur = db.relationship('User', foreign_keys=[superviseur_id])
    type = db.Column(db.String(50))
    # installation, maintenance, depannage, audit, ftth, wifi, videosurveillance, etc.
    statut = db.Column(db.String(20), default='planifie')
    # planifie, en_cours, termine, annule, reporte
    priorite = db.Column(db.String(20), default='normale')  # basse, normale, haute, urgente
    titre = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    date_planifiee = db.Column(db.DateTime)
    date_debut = db.Column(db.DateTime)
    date_fin = db.Column(db.DateTime)
    duree_minutes = db.Column(db.Integer)
    lieu = db.Column(db.String(200))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    materiels_utilises = db.Column(db.Text)
    observations = db.Column(db.Text)
    recommandations = db.Column(db.Text)
    signature_client = db.Column(db.Text)  # Base64 de la signature
    satisfaction_client = db.Column(db.Integer)  # 1-5
    facturable = db.Column(db.Boolean, default=True)
    facture_id = db.Column(db.Integer, db.ForeignKey('factures.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    photos = db.relationship('InterventionPhoto', backref='intervention', lazy='dynamic', cascade='all, delete-orphan')


class InterventionPhoto(db.Model):
    __tablename__ = 'intervention_photos'
    id = db.Column(db.Integer, primary_key=True)
    intervention_id = db.Column(db.Integer, db.ForeignKey('interventions.id'), nullable=False)
    chemin = db.Column(db.String(300), nullable=False)
    legende = db.Column(db.String(200))
    type = db.Column(db.String(20), default='avant')  # avant, pendant, apres
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class RapportJournalier(db.Model):
    __tablename__ = 'rapports_journaliers'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    employe = db.relationship('User')
    date = db.Column(db.Date, default=date.today)
    activites_realisees = db.Column(db.Text, nullable=False)
    temps_passe = db.Column(db.Text)
    resultats_obtenus = db.Column(db.Text)
    difficultes = db.Column(db.Text)
    recommandations = db.Column(db.Text)
    kilometrage = db.Column(db.Integer, default=0)
    statut = db.Column(db.String(20), default='soumis')  # soumis, valide, rejete
    valide_par_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    valide_par = db.relationship('User', foreign_keys=[valide_par_id])
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    __table_args__ = (db.UniqueConstraint('user_id', 'date', name='uq_rapport_user_date'),)


# ===== FTTH =====

class ZoneFTTH(db.Model):
    __tablename__ = 'zones_ftth'
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    couverture = db.Column(db.Text)  # GeoJSON ou description
    est_active = db.Column(db.Boolean, default=True)
    abonnements = db.relationship('AbonnementFTTH', backref='zone', lazy='dynamic')


class PlanFTTH(db.Model):
    __tablename__ = 'plans_ftth'
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    debit_download = db.Column(db.Integer)  # Mbps
    debit_upload = db.Column(db.Integer)  # Mbps
    prix_mensuel = db.Column(db.Numeric(15, 2), nullable=False)
    frais_installation = db.Column(db.Numeric(15, 2), default=0)
    duree_engagement = db.Column(db.Integer, default=0)  # mois
    est_actif = db.Column(db.Boolean, default=True)
    abonnements = db.relationship('AbonnementFTTH', backref='plan', lazy='dynamic')


class AbonnementFTTH(db.Model):
    __tablename__ = 'abonnements_ftth'
    id = db.Column(db.Integer, primary_key=True)
    numero = db.Column(db.String(20), unique=True, nullable=False)
    client_id = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable=False)
    plan_id = db.Column(db.Integer, db.ForeignKey('plans_ftth.id'), nullable=False)
    zone_id = db.Column(db.Integer, db.ForeignKey('zones_ftth.id'))
    technicien_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    technicien = db.relationship('User')
    statut = db.Column(db.String(20), default='actif')
    # actif, suspendu, resilié, en_attente, en_installation
    adresse_installation = db.Column(db.Text)
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    date_installation = db.Column(db.Date)
    date_activation = db.Column(db.Date)
    date_expiration = db.Column(db.Date)
    date_resiliation = db.Column(db.Date)
    ip_attribuee = db.Column(db.String(45))
    mac_onu = db.Column(db.String(20))
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ===== RESSOURCES HUMAINES =====

class Employe(db.Model):
    __tablename__ = 'employes'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True, nullable=False)
    user = db.relationship('User')
    matricule = db.Column(db.String(20), unique=True, nullable=False)
    poste = db.Column(db.String(100))
    departement = db.Column(db.String(100))
    date_embauche = db.Column(db.Date)
    type_contrat = db.Column(db.String(50))  # CDI, CDD, Stage, Freelance
    salaire_base = db.Column(db.Numeric(15, 2))
    cnps = db.Column(db.String(20))
    cni = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    presences = db.relationship('Presence', backref='employe', lazy='dynamic')
    conges = db.relationship('Conge', backref='employe', lazy='dynamic')


class Presence(db.Model):
    __tablename__ = 'presences'
    id = db.Column(db.Integer, primary_key=True)
    employe_id = db.Column(db.Integer, db.ForeignKey('employes.id'), nullable=False)
    date = db.Column(db.Date, default=date.today)
    heure_arrivee = db.Column(db.Time)
    heure_depart = db.Column(db.Time)
    statut = db.Column(db.String(20), default='present')  # present, absent, retard, conge
    notes = db.Column(db.Text)
    __table_args__ = (db.UniqueConstraint('employe_id', 'date', name='uq_presence_employe_date'),)


class Conge(db.Model):
    __tablename__ = 'conges'
    id = db.Column(db.Integer, primary_key=True)
    employe_id = db.Column(db.Integer, db.ForeignKey('employes.id'), nullable=False)
    type = db.Column(db.String(50))  # annuel, maladie, maternite, sans_solde
    date_debut = db.Column(db.Date, nullable=False)
    date_fin = db.Column(db.Date, nullable=False)
    nb_jours = db.Column(db.Integer)
    motif = db.Column(db.Text)
    statut = db.Column(db.String(20), default='demande')  # demande, approuve, refuse
    approuve_par_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    approuve_par = db.relationship('User')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# ===== BOUTIQUE =====

class Categorie(db.Model):
    __tablename__ = 'categories'
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    slug = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)
    image = db.Column(db.String(300))
    parent_id = db.Column(db.Integer, db.ForeignKey('categories.id'))
    parent = db.relationship('Categorie', remote_side=[id])
    ordre = db.Column(db.Integer, default=0)
    est_active = db.Column(db.Boolean, default=True)
    produits = db.relationship('Produit', backref='categorie', lazy='dynamic')


class Marque(db.Model):
    __tablename__ = 'marques'
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    logo = db.Column(db.String(300))
    description = db.Column(db.Text)
    produits = db.relationship('Produit', backref='marque', lazy='dynamic')


class Produit(db.Model):
    __tablename__ = 'produits'
    id = db.Column(db.Integer, primary_key=True)
    reference = db.Column(db.String(50), unique=True, nullable=False)
    nom = db.Column(db.String(200), nullable=False)
    slug = db.Column(db.String(200), unique=True, nullable=False)
    description = db.Column(db.Text)
    description_courte = db.Column(db.String(500))
    categorie_id = db.Column(db.Integer, db.ForeignKey('categories.id'))
    marque_id = db.Column(db.Integer, db.ForeignKey('marques.id'))
    prix_achat = db.Column(db.Numeric(15, 2), default=0)
    prix_vente = db.Column(db.Numeric(15, 2), nullable=False)
    prix_promo = db.Column(db.Numeric(15, 2))
    stock = db.Column(db.Integer, default=0)
    stock_min = db.Column(db.Integer, default=0)
    image_principale = db.Column(db.String(300))
    est_actif = db.Column(db.Boolean, default=True)
    est_en_vedette = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    @property
    def prix_affiche(self):
        return self.prix_promo if self.prix_promo else self.prix_vente

    @property
    def en_stock(self):
        return self.stock > 0


class Commande(db.Model):
    __tablename__ = 'commandes'
    id = db.Column(db.Integer, primary_key=True)
    numero = db.Column(db.String(20), unique=True, nullable=False)
    client_id = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable=False)
    statut = db.Column(db.String(20), default='en_attente')
    # en_attente, confirmee, en_preparation, expediee, livree, annulee
    montant_ht = db.Column(db.Numeric(15, 2), default=0)
    montant_ttc = db.Column(db.Numeric(15, 2), default=0)
    notes = db.Column(db.Text)
    adresse_livraison = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    lignes = db.relationship('LigneCommande', backref='commande', lazy='dynamic', cascade='all, delete-orphan')


class LigneCommande(db.Model):
    __tablename__ = 'lignes_commandes'
    id = db.Column(db.Integer, primary_key=True)
    commande_id = db.Column(db.Integer, db.ForeignKey('commandes.id'), nullable=False)
    produit_id = db.Column(db.Integer, db.ForeignKey('produits.id'), nullable=False)
    produit = db.relationship('Produit')
    quantite = db.Column(db.Integer, default=1)
    prix_unitaire = db.Column(db.Numeric(15, 2))
    montant = db.Column(db.Numeric(15, 2))
