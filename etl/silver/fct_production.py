import pandas as pd

from utils.config import BRONZE_DIR, SILVER_DIR

SELECTED_COLUMNS = [
    "date_heure",
    "date",
    "heure",
    "consommation",
    "prevision_j1",
    "prevision_j",
    "fioul",
    "charbon",
    "gaz",
    "nucleaire",
    "eolien",
    "solaire",
    "hydraulique",
    "pompage",
    "bioenergies",
    "ech_physiques",
    "taux_co2",
]


def get_latest_bronze_file():
    """Récupère le fichier JSON le plus récent dans data/bronze/."""
    json_files = sorted(BRONZE_DIR.glob("eco2mix_*.json"))
    if not json_files:
        raise FileNotFoundError(f"Aucun fichier JSON trouvé dans {BRONZE_DIR}")
    return json_files[-1]


def transform_fct_production() -> str:
    """
    Nettoie le dernier JSON brut et crée la table de faits fct_production
    au format Parquet dans data/silver/.
    """
    bronze_file = get_latest_bronze_file()
    print(f"[Silver - fct_production] Lecture de : {bronze_file.name}")

    # 1. Chargement du JSON dans un DataFrame Pandas
    df = pd.read_json(bronze_file)

    # 2. Sélection des colonnes utiles
    cols_to_keep = [col for col in SELECTED_COLUMNS if col in df.columns]
    df = df[cols_to_keep].copy()

    # 3. Nettoyage : suppression des lignes vides et des doublons
    df = df.dropna(subset=["consommation"])
    df = df.drop_duplicates(subset=["date_heure"])

    # 4. Typage : conversion en datetime (fuseau Europe/Paris) et tri
    df["date_heure"] = pd.to_datetime(df["date_heure"], utc=True).dt.tz_convert("Europe/Paris")
    df = df.sort_values("date_heure").reset_index(drop=True)

    # 5. Clé étrangère vers dim_date (ex: 20261120)
    df["date_id"] = df["date_heure"].dt.strftime("%Y%m%d").astype(int)

    # 6. Sauvegarde en Parquet
    SILVER_DIR.mkdir(parents=True, exist_ok=True)
    output_path = SILVER_DIR / "fct_production.parquet"
    df.to_parquet(output_path, index=False)

    print(f"[Silver - fct_production] Succès : {len(df)} lignes -> {output_path}")
    return str(output_path)


if __name__ == "__main__":
    transform_fct_production()