import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine

from utils.config import DB_PATH, GOLD_DIR, SILVER_DIR


def get_engine() -> Engine:
    """Crée et retourne le moteur SQLAlchemy connecté à la base SQLite."""
    GOLD_DIR.mkdir(parents=True, exist_ok=True)
    return create_engine(f"sqlite:///{DB_PATH}")


def load_silver_to_db() -> None:
    """
    Charge les fichiers Parquet de la couche Silver dans la base SQLite
    pour permettre les transformations Gold en SQL.
    """
    engine = get_engine()

    tables = {
        "silver_fct_production": SILVER_DIR / "fct_production.parquet",
        "silver_dim_date": SILVER_DIR / "dim_date.parquet",
    }

    for table_name, file_path in tables.items():
        if not file_path.exists():
            raise FileNotFoundError(f"Fichier Silver manquant : {file_path}")

        df = pd.read_parquet(file_path)
        df.to_sql(table_name, con=engine, if_exists="replace", index=False)
        print(f"[DB] Table '{table_name}' chargée ({len(df)} lignes).")


if __name__ == "__main__":
    load_silver_to_db()