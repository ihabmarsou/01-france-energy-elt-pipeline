from pathlib import Path

# Chemins du projet (fonctionne sur Windows, Mac et Linux)
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
BRONZE_DIR = DATA_DIR / "bronze"
SILVER_DIR = DATA_DIR / "silver"
GOLD_DIR = DATA_DIR / "gold"
# Base de données SQLite (couche Gold)
DB_PATH = GOLD_DIR / "eco2mix.db"

# Configuration de l'API ODRÉ (Éco2mix temps réel)
ODRE_API_URL = (
    "https://odre.opendatasoft.com/api/explore/v2.1/"
    "catalog/datasets/eco2mix-national-tr/records"
)

