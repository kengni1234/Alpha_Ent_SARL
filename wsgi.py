"""
ALPHA ENT SARL - Point d'entrée WSGI pour PythonAnywhere
Variable `application` exposée pour WSGI compatibility
"""
import sys
import os

# Ajouter le chemin du projet au PYTHONPATH
project_home = '/home/yourusername/alpha_ent'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

# Charger les variables d'environnement depuis .env si disponible
try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(project_home, '.env'))
except ImportError:
    pass

from app import create_app

application = create_app()

if __name__ == '__main__':
    application.run(debug=False)
