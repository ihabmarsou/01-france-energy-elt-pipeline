import json
from datetime import datetime
import requests

from utils.config import BRONZE_DIR, ODRE_API_URL


def extract_eco2mix(limit: int = 100) -> str:
    """
    Récupère les derniers relevés Éco2mix depuis l'API ODRÉ
    et sauvegarde la réponse brute en JSON dans data/bronze/.
    """
    params = {
        "limit": limit,
        "where": "consommation IS NOT NULL",
        "order_by": "date_heure desc",
        "timezone": "Europe/Paris",
    }

    print(f"Appel de l'API ODRÉ ({limit} enregistrements)...")
    response = requests.get(ODRE_API_URL, params=params, timeout=30)
    response.raise_for_status()  # Lève une erreur si l'API répond autre chose que 200 OK

    data = response.json()
    records = data.get("results", [])

    # Création du dossier bronze s'il n'existe pas encore
    BRONZE_DIR.mkdir(parents=True, exist_ok=True)

    # Nom de fichier horodaté pour garder un historique propre
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = BRONZE_DIR / f"eco2mix_{timestamp}.json"

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)

    print(f"Succès : {len(records)} lignes sauvegardées dans {output_path}")
    return str(output_path)


if __name__ == "__main__":
    extract_eco2mix()