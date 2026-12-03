import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

# Charge les variables du fichier .env
load_dotenv()


def get_engine() -> Engine:
    """Crée et retourne le moteur SQLAlchemy connecté à PostgreSQL."""
    user = os.getenv("POSTGRES_USER")
    password = os.getenv("POSTGRES_PASSWORD")
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5432")
    db = os.getenv("POSTGRES_DB")

    url = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{db}"
    return create_engine(url)


def execute_sql_file(sql_path: Path) -> None:
    """Lit un fichier .sql et exécute les requêtes dans PostgreSQL."""
    if not sql_path.exists():
        raise FileNotFoundError(f"Fichier SQL introuvable : {sql_path}")

    sql_content = sql_path.read_text(encoding="utf-8")
    statements = [stmt.strip() for stmt in sql_content.split(";") if stmt.strip()]

    engine = get_engine()
    with engine.begin() as conn:
        for stmt in statements:
            conn.execute(text(stmt))


def test_connection() -> None:
    """Vérifie la connexion et affiche les schémas disponibles."""
    engine = get_engine()
    with engine.connect() as conn:
        result = conn.execute(
            text(
                "SELECT schema_name FROM information_schema.schemata "
                "WHERE schema_name IN ('bronze', 'silver', 'gold') "
                "ORDER BY schema_name;"
            )
        )
        schemas = [row[0] for row in result]
        print(f"[DB] Connexion PostgreSQL réussie ! Schémas trouvés : {schemas}")


if __name__ == "__main__":
    test_connection()