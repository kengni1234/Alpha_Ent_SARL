# ALPHA ENT SARL — Guide de Déploiement PythonAnywhere
# ========================================================

## ÉTAPE 1 — Créer un compte PythonAnywhere
1. Allez sur https://www.pythonanywhere.com
2. Créez un compte (Free ou Hacker Plan minimum recommandé)
3. Notez votre USERNAME (ex: alphaent)

---

## ÉTAPE 2 — Ouvrir un terminal Bash
Dashboard → Consoles → Bash

---

## ÉTAPE 3 — Cloner / Uploader le projet

### Option A : Upload via ZIP
```bash
# Depuis l'onglet Files, uploadez alpha_ent.zip
# Puis dans le terminal :
cd ~
unzip alpha_ent.zip -d alpha_ent
```

### Option B : Depuis GitHub
```bash
cd ~
git clone https://github.com/votre-repo/alpha_ent.git
```

---

## ÉTAPE 4 — Créer le virtualenv
```bash
cd ~/alpha_ent
python3.10 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

---

## ÉTAPE 5 — Créer la base de données PostgreSQL
1. Dashboard → Databases → PostgreSQL
2. Créez une base : `alpha_ent`
3. Notez : hostname, username, password, database name
4. Format de connexion :
   `postgresql://USERNAME:PASSWORD@USERNAME.postgres.pythonanywhere-services.com/USERNAME$alpha_ent`

---

## ÉTAPE 6 — Configurer les variables d'environnement
```bash
cd ~/alpha_ent
cp .env.example .env
nano .env
```
Remplissez toutes les valeurs, notamment :
- `DATABASE_URL` avec l'URL PostgreSQL ci-dessus
- `SECRET_KEY` avec une chaîne aléatoire longue
- `JWT_SECRET_KEY` différent de SECRET_KEY
- Coordonnées mail si SMTP Gmail activé

---

## ÉTAPE 7 — Initialiser la base de données
```bash
cd ~/alpha_ent
source venv/bin/activate
export FLASK_ENV=production
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```
> ⚠️ Si Flask-Migrate pose problème, l'app crée les tables automatiquement au 1er lancement via `db.create_all()`

---

## ÉTAPE 8 — Configurer l'application Web WSGI

### 8.1 — Dans PythonAnywhere Dashboard → Web → Add new web app
- Choisissez : **Manual configuration**
- Version Python : **Python 3.10**

### 8.2 — Configurer le fichier WSGI
Cliquez sur le lien du fichier WSGI (ex: `/var/www/alphaent_pythonanywhere_com_wsgi.py`)

Remplacez **tout le contenu** par :

```python
import sys
import os

project_home = '/home/alphaent/alpha_ent'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

from dotenv import load_dotenv
load_dotenv(os.path.join(project_home, '.env'))

from app import create_app
application = create_app()
```
> Remplacez `alphaent` par votre USERNAME réel.

### 8.3 — Configurer le Virtualenv
Dans Web → Virtualenv, entrez :
```
/home/alphaent/alpha_ent/venv
```

### 8.4 — Configurer les fichiers statiques
Dans Web → Static files, ajoutez :

| URL              | Directory                                   |
|------------------|---------------------------------------------|
| `/static/`       | `/home/alphaent/alpha_ent/static/`          |

---

## ÉTAPE 9 — Relancer l'application
Cliquez sur **Reload** (bouton vert) dans l'onglet Web.

---

## ÉTAPE 10 — Vérifier le déploiement
Accédez à : `https://alphaent.pythonanywhere.com`

En cas d'erreur, consultez :
- Web → Error log
- Web → Server log
- `~/alpha_ent/logs/alpha_ent.log`

---

## IDENTIFIANTS PAR DÉFAUT

```
URL Connexion : https://votre-domaine.pythonanywhere.com/auth/login
Username     : superadmin
Password     : AlphaEnt@2024!
```
⚠️ **CHANGEZ CE MOT DE PASSE IMMÉDIATEMENT après la première connexion !**

---

## STRUCTURE DU PROJET
```
alpha_ent/
├── app.py              ← Application factory Flask
├── wsgi.py             ← Point d'entrée WSGI (PythonAnywhere)
├── config.py           ← Configuration (dev/prod/test)
├── requirements.txt    ← Dépendances Python
├── .env.example        ← Template variables d'environnement
├── .env                ← Variables d'environnement (à créer)
│
├── models/             ← Modèles SQLAlchemy
│   ├── user.py         ← User, Role, ActionLog
│   ├── client.py       ← Client, Contact, CRM, Pipeline
│   ├── billing.py      ← Devis, Facture, Paiement, Relance
│   └── operations.py   ← Intervention, FTTH, RH, Boutique
│
├── routes/             ← Routes / Blueprints Flask
│   ├── public.py       ← Site vitrine
│   ├── auth_routes.py  ← Authentification + 2FA
│   ├── admin_routes.py ← Back-office + Dashboard
│   ├── client_routes.py← Portail client
│   ├── crm_routes.py   ← CRM
│   ├── billing_routes.py← Facturation
│   ├── recovery_routes.py← Recouvrement
│   ├── intervention_routes.py← Interventions
│   ├── report_routes.py← Rapports PDF/Excel
│   ├── hr_routes.py    ← RH
│   ├── ftth_routes.py  ← FTTH
│   ├── shop_routes.py  ← Boutique
│   └── api_routes.py   ← API REST JWT
│
├── services/           ← Logique métier
│   ├── pdf_service.py  ← Génération PDF (ReportLab)
│   ├── excel_service.py← Export Excel (openpyxl)
│   └── numbering.py    ← Numérotation automatique
│
├── templates/          ← Templates Jinja2
│   ├── base.html       ← Layout principal avec sidebar
│   ├── public/         ← Site vitrine
│   ├── auth/           ← Login, 2FA, Profil
│   ├── admin/          ← Dashboard, Utilisateurs, Logs
│   ├── client/         ← Portail client
│   ├── crm/            ← CRM
│   ├── billing/        ← Facturation
│   ├── recovery/       ← Recouvrement
│   ├── interventions/  ← Interventions + Rapports
│   ├── ftth/           ← Abonnements FTTH
│   ├── shop/           ← Boutique
│   ├── hr/             ← RH
│   ├── reports/        ← Centre de rapports
│   └── errors/         ← 403, 404, 500
│
└── static/             ← Assets statiques
    ├── css/main.css    ← Styles complets
    ├── js/main.js      ← JavaScript interactif
    └── uploads/        ← Fichiers uploadés
```

---

## RÔLES ET ACCÈS

| Rôle              | Accès Principal                                      |
|-------------------|------------------------------------------------------|
| super_admin       | Tout (accès complet)                                 |
| admin             | Dashboard, Utilisateurs, tous les modules            |
| technicien        | Interventions, Rapports journaliers                  |
| commercial        | CRM, Clients, Pipeline, Devis                        |
| recouvrement      | Recouvrement, Factures impayées, Relances            |
| comptable         | Facturation, Paiements, Exports                      |
| client            | Portail client (factures, abonnements, support)      |

---

## MISE À JOUR

```bash
cd ~/alpha_ent
source venv/bin/activate
git pull  # ou re-upload les fichiers modifiés
flask db migrate -m "Update"
flask db upgrade
# Puis cliquer Reload dans Dashboard Web
```

---

## SAUVEGARDES AUTOMATIQUES

Ajoutez dans PythonAnywhere → Tasks (Scheduled) :
```bash
cd ~/alpha_ent && source venv/bin/activate && pg_dump $DATABASE_URL > ~/backups/alpha_ent_$(date +%Y%m%d).sql
```
Fréquence : Quotidienne

---

## CONTACT & SUPPORT TECHNIQUE

ALPHA ENT SARL
Email : contact@alphaent.cm
Tél   : +237 XXX XXX XXX
