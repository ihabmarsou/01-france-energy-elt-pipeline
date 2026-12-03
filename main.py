import sys
import time
from datetime import datetime

from elt.bronze.ingest_api import run_bronze_pipeline
from elt.silver.run_silver import run_silver_pipeline


def main() -> None:
    start_time = time.perf_counter()
    print("=" * 60)
    print(f"[PIPELINE] Démarrage Bronze -> Silver ({datetime.now():%Y-%m-%d %H:%M:%S})")
    print("=" * 60)

    try:
        print("\n--- ÉTAPE 1 : COUCHE BRONZE ---")
        extraction_id = run_bronze_pipeline()
        print(f"[PIPELINE] Bronze terminé (extraction_id={extraction_id}).")

        print("\n--- ÉTAPE 2 : COUCHE SILVER ---")
        run_silver_pipeline()
        print("[PIPELINE] Silver terminé.")

    except Exception as exc:
        print(f"\n[ERREUR] Le pipeline s'est arrêté : {exc}", file=sys.stderr)
        sys.exit(1)

    elapsed = time.perf_counter() - start_time
    print("\n" + "=" * 60)
    print(f"[PIPELINE] Exécution complète réussie en {elapsed:.2f}s.")
    print("=" * 60)


if __name__ == "__main__":
    main()