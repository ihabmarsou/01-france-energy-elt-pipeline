import json
import uuid
from datetime import datetime
from typing import Any

import pandas as pd
import requests

from utils.config import BRONZE_DIR, ODRE_API_URL
from utils.db import get_engine


def extract_from_api(
    url: str,
    source_name: str,
    params: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
    data_key: str | None = "results",
    timeout: int = 30,
) -> list[dict]:
    """
    Appelle n'importe quelle API REST (GET), extrait la liste des enregistrements
    et archive la réponse brute en JSON dans data/bronze/<source_name>/.
    """
    print(f"[EXTRACT - {source_name}] Appel de l'API...")
    response = requests.get(
        url=url,
        params=params,
        headers=headers,
        timeout=timeout,
    )
    response.raise_for_status()

    payload = response.json()
    records = payload.get(data_key, []) if data_key else payload

    if not isinstance(records, list):
        raise ValueError(
            f"Format inattendu pour {source_name} : une liste était attendue sous la clé '{data_key}'."
        )

    # Création du sous-dossier dédié à l'API (ex: data/bronze/eco2mix/)
    source_dir = BRONZE_DIR / source_name
    source_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = source_dir / f"{source_name}_{timestamp}.json"

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)

    print(f"[EXTRACT - {source_name}] {len(records)} lignes archivées dans {output_path}")
    return records


def load_bronze(
    records: list[dict],
    table_name: str,
    extraction_id: str | None = None,
    if_exists: str = "append",
) -> None:
    """
    Insère les données brutes en mode append dans le schéma bronze,
    en ajoutant extraction_id et loaded_at pour tracer chaque snapshot.
    """
    if not records:
        print(f"[BRONZE - {table_name}] Aucune donnée à charger.")
        return

    df = pd.DataFrame(records)

    # Métadonnées de traçabilité du snapshot
    df["extraction_id"] = extraction_id or str(uuid.uuid4())
    df["loaded_at"] = datetime.now()

    engine = get_engine()
    df.to_sql(
        name=table_name,
        con=engine,
        schema="bronze",
        if_exists=if_exists,
        index=False,
        chunksize=1000,
        method="multi",
    )
    print(
        f"[BRONZE - {table_name}] {len(df)} lignes ajoutées "
        f"(extraction_id={df['extraction_id'].iloc[0]})."
    )


def run_bronze_pipeline() -> str:
    """Exécute l'extraction et le chargement Bronze des 5 API sous un même extraction_id."""
    current_extraction_id = str(uuid.uuid4())
    print(f"--- Début de l'extraction : {current_extraction_id} ---")

    # 1. Éco2mix National
    eco2mix_records = extract_from_api(
        url=ODRE_API_URL,
        source_name="eco2mix",
        params={
            "limit": 100,
            "where": "consommation IS NOT NULL",
            "order_by": "date_heure desc",
            "timezone": "Europe/Paris",
        },
        data_key="results",
    )
    load_bronze(eco2mix_records, table_name="raw_eco2mix", extraction_id=current_extraction_id)

    # 2. Températures quotidiennes régionales
    temp_records = extract_from_api(
        url="https://odre.opendatasoft.com/api/explore/v2.1/catalog/datasets/temperature-quotidienne-regionale/records",
        source_name="temperatures",
        params={"limit": 100, "order_by": "date desc"},
        data_key="results",
    )
    load_bronze(temp_records, table_name="raw_temperatures", extraction_id=current_extraction_id)

    # 3. Éco2mix Régional
    eco2mix_reg_records = extract_from_api(
        url="https://odre.opendatasoft.com/api/explore/v2.1/catalog/datasets/eco2mix-regional-tr/records",
        source_name="eco2mix_regional",
        params={
            "limit": 100,
            "where": "consommation IS NOT NULL",
            "order_by": "date_heure desc",
            "timezone": "Europe/Paris",
        },
        data_key="results",
    )
    load_bronze(eco2mix_reg_records, table_name="raw_eco2mix_regional", extraction_id=current_extraction_id)

    # 4. Consommation quotidienne brute
    conso_brute_records = extract_from_api(
        url="https://odre.opendatasoft.com/api/explore/v2.1/catalog/datasets/consommation-quotidienne-brute/records",
        source_name="conso_brute",
        params={"limit": 100, "order_by": "date_heure desc", "timezone": "Europe/Paris"},
        data_key="results",
    )
    load_bronze(conso_brute_records, table_name="raw_conso_brute", extraction_id=current_extraction_id)

    # 5. Parc de production installé
    parc_records = extract_from_api(
        url="https://odre.opendatasoft.com/api/explore/v2.1/catalog/datasets/parc-prod-par-filiere/records",
        source_name="parc_production",
        params={"limit": 100},
        data_key="results",
    )
    load_bronze(parc_records, table_name="raw_parc_production", extraction_id=current_extraction_id)

    return current_extraction_id


if __name__ == "__main__":
    run_bronze_pipeline()