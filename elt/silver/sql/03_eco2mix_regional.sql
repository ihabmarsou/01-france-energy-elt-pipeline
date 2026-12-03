CREATE TABLE IF NOT EXISTS silver.eco2mix_regional (
    date_heure        TIMESTAMPTZ NOT NULL,
    code_insee_region TEXT NOT NULL,
    libelle_region    TEXT,
    nature            TEXT,
    date_releve       DATE NOT NULL,
    heure_releve      TIME NOT NULL,
    consommation      INTEGER,
    thermique         INTEGER,
    nucleaire         INTEGER,
    eolien            INTEGER,
    solaire           INTEGER,
    hydraulique       INTEGER,
    pompage           INTEGER,
    bioenergies       INTEGER,
    ech_physiques     INTEGER,
    extraction_id     UUID NOT NULL,
    loaded_at         TIMESTAMP NOT NULL,
    PRIMARY KEY (date_heure, code_insee_region)
);

WITH latest_snapshot AS (
    SELECT extraction_id
    FROM bronze.raw_eco2mix_regional
    ORDER BY loaded_at DESC
    LIMIT 1
)
INSERT INTO silver.eco2mix_regional (
    date_heure, code_insee_region, libelle_region, nature,
    date_releve, heure_releve, consommation, thermique,
    nucleaire, eolien, solaire, hydraulique, pompage,
    bioenergies, ech_physiques, extraction_id, loaded_at
)
SELECT DISTINCT ON (date_heure::TIMESTAMPTZ, TRIM(code_insee_region::TEXT))
    date_heure::TIMESTAMPTZ,
    TRIM(code_insee_region::TEXT),
    TRIM(libelle_region),
    TRIM(nature),
    date::DATE,
    heure::TIME,
    consommation::INTEGER,
    thermique::INTEGER,
    nucleaire::INTEGER,
    eolien::INTEGER,
    solaire::INTEGER,
    hydraulique::INTEGER,
    pompage::INTEGER,
    bioenergies::INTEGER,
    ech_physiques::INTEGER,
    extraction_id::UUID,
    loaded_at::TIMESTAMP
FROM bronze.raw_eco2mix_regional
WHERE extraction_id = (SELECT extraction_id FROM latest_snapshot)
  AND date_heure IS NOT NULL
  AND code_insee_region IS NOT NULL
ORDER BY date_heure::TIMESTAMPTZ, TRIM(code_insee_region::TEXT), loaded_at DESC
ON CONFLICT (date_heure, code_insee_region) DO UPDATE SET
    consommation  = EXCLUDED.consommation,
    thermique     = EXCLUDED.thermique,
    nucleaire     = EXCLUDED.nucleaire,
    eolien        = EXCLUDED.eolien,
    solaire       = EXCLUDED.solaire,
    hydraulique   = EXCLUDED.hydraulique,
    pompage       = EXCLUDED.pompage,
    bioenergies   = EXCLUDED.bioenergies,
    ech_physiques = EXCLUDED.ech_physiques,
    extraction_id = EXCLUDED.extraction_id,
    loaded_at     = EXCLUDED.loaded_at;