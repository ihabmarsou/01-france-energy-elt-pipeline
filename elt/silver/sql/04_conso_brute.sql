CREATE TABLE IF NOT EXISTS silver.conso_quotidienne_brute (
    date_heure                         TIMESTAMPTZ PRIMARY KEY,
    date_releve                        DATE NOT NULL,
    heure_releve                       TIME NOT NULL,
    consommation_brute_gaz_grtgaz      INTEGER,
    statut_grtgaz                      TEXT,
    consommation_brute_gaz_terega      INTEGER,
    statut_terega                      TEXT,
    consommation_brute_gaz_totale      INTEGER,
    consommation_brute_electricite_rte INTEGER,
    statut_rte                         TEXT,
    consommation_brute_totale          INTEGER,
    extraction_id                      UUID NOT NULL,
    loaded_at                          TIMESTAMP NOT NULL
);

WITH latest_snapshot AS (
    SELECT extraction_id
    FROM bronze.raw_conso_brute
    ORDER BY loaded_at DESC
    LIMIT 1
)
INSERT INTO silver.conso_quotidienne_brute (
    date_heure, date_releve, heure_releve,
    consommation_brute_gaz_grtgaz, statut_grtgaz,
    consommation_brute_gaz_terega, statut_terega,
    consommation_brute_gaz_totale,
    consommation_brute_electricite_rte, statut_rte,
    consommation_brute_totale, extraction_id, loaded_at
)
SELECT DISTINCT ON (date_heure::TIMESTAMPTZ)
    date_heure::TIMESTAMPTZ,
    TO_DATE(date, 'DD/MM/YYYY'),
    heure::TIME,
    consommation_brute_gaz_grtgaz::INTEGER,
    TRIM(statut_grtgaz),
    consommation_brute_gaz_terega::INTEGER,
    TRIM(statut_terega),
    consommation_brute_gaz_totale::INTEGER,
    consommation_brute_electricite_rte::INTEGER,
    TRIM(statut_rte),
    consommation_brute_totale::INTEGER,
    extraction_id::UUID,
    loaded_at::TIMESTAMP
FROM bronze.raw_conso_brute
WHERE extraction_id = (SELECT extraction_id FROM latest_snapshot)
  AND date_heure IS NOT NULL
ORDER BY date_heure::TIMESTAMPTZ, loaded_at DESC
ON CONFLICT (date_heure) DO UPDATE SET
    consommation_brute_gaz_grtgaz      = EXCLUDED.consommation_brute_gaz_grtgaz,
    statut_grtgaz                      = EXCLUDED.statut_grtgaz,
    consommation_brute_gaz_terega      = EXCLUDED.consommation_brute_gaz_terega,
    statut_terega                      = EXCLUDED.statut_terega,
    consommation_brute_gaz_totale      = EXCLUDED.consommation_brute_gaz_totale,
    consommation_brute_electricite_rte = EXCLUDED.consommation_brute_electricite_rte,
    statut_rte                         = EXCLUDED.statut_rte,
    consommation_brute_totale          = EXCLUDED.consommation_brute_totale,
    extraction_id                      = EXCLUDED.extraction_id,
    loaded_at                          = EXCLUDED.loaded_at;