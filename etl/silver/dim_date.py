import pandas as pd

from utils.config import SILVER_DIR


def transform_dim_date() -> str:
    """
    Génère la table de dimension dim_date à partir des dates présentes
    dans fct_production.parquet.
    """
    fct_path = SILVER_DIR / "fct_production.parquet"
    if not fct_path.exists():
        raise FileNotFoundError(
            f"Fichier introuvable : {fct_path}. Lance d'abord fct_production.py."
        )

    print(f"[Silver - dim_date] Lecture de : {fct_path.name}")
    df_fct = pd.read_parquet(fct_path, columns=["date_heure"])

    # Extraction des dates uniques (sans l'heure)
    unique_dates = pd.to_datetime(df_fct["date_heure"].dt.date.unique())
    df_dim = pd.DataFrame({"date": unique_dates}).sort_values("date").reset_index(drop=True)

    # Construction des attributs temporels
    df_dim["date_id"] = df_dim["date"].dt.strftime("%Y%m%d").astype(int)
    df_dim["annee"] = df_dim["date"].dt.year
    df_dim["mois"] = df_dim["date"].dt.month
    df_dim["nom_mois"] = df_dim["date"].dt.month_name()
    df_dim["jour"] = df_dim["date"].dt.day
    df_dim["jour_semaine"] = df_dim["date"].dt.dayofweek + 1  # 1 = Lundi, 7 = Dimanche
    df_dim["nom_jour"] = df_dim["date"].dt.day_name()
    df_dim["trimestre"] = df_dim["date"].dt.quarter
    df_dim["est_weekend"] = df_dim["jour_semaine"].isin([6, 7])

    # Réorganisation pour mettre la clé primaire en premier
    cols = [
        "date_id",
        "date",
        "annee",
        "trimestre",
        "mois",
        "nom_mois",
        "jour",
        "jour_semaine",
        "nom_jour",
        "est_weekend",
    ]
    df_dim = df_dim[cols]

    # Sauvegarde en Parquet
    output_path = SILVER_DIR / "dim_date.parquet"
    df_dim.to_parquet(output_path, index=False)

    print(f"[Silver - dim_date] Succès : {len(df_dim)} jours -> {output_path}")
    print("\nAperçu de dim_date :")
    print(df_dim.head())

    return str(output_path)


if __name__ == "__main__":
    transform_dim_date()