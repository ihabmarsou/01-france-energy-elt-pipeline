from pathlib import Path
from sqlalchemy import text

from utils.db import get_engine

SQL_DIR = Path(__file__).resolve().parent / "sql"


def run_silver_pipeline() -> None:
    """Exécute tous les scripts SQL du dossier etl/silver/sql/ dans l'ordre alphabétique."""
    sql_files = sorted(SQL_DIR.glob("*.sql"))

    if not sql_files:
        print(f"[SILVER] Aucun fichier SQL trouvé dans {SQL_DIR}")
        return

    engine = get_engine()

    for sql_file in sql_files:
        print(f"[SILVER] Exécution de {sql_file.name}...")
        query = sql_file.read_text(encoding="utf-8")

        with engine.begin() as conn:
            conn.execute(text(query))

        print(f"[SILVER] {sql_file.name} exécuté avec succès.")


if __name__ == "__main__":
    run_silver_pipeline()