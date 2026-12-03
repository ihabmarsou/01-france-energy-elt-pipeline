CREATE SCHEMA IF NOT EXISTS silver;

CREATE TABLE IF NOT EXISTS silver.eco2mix_national (
    date_heure      TIMESTAMPTZ PRIMARY KEY,
    date_releve     DATE NOT NULL,
    heure_releve    TIME NOT NULL,
    perimetre       TEXT,
    nature          TEXT,
    consommation    INTEGER,
    prevision_j1    INTEGER,
    prevision_j     INTEGER,
    fioul           INTEGER,
    charbon         INTEGER,
    gaz             INTEGER,
    nucleaire       INTEGER,
    eolien          INTEGER,
    solaire         INTEGER,
    hydraulique     INTEGER,
    pompage         INTEGER,
    bioenergies     INTEGER,
    ech_physiques   INTEGER,
    taux_co2        INTEGER,
    extraction_id   UUID NOT NULL,
    loaded_at       TIMESTAMP NOT NULL
);

WITH latest_snapshot AS (
    SELECT extraction_id
    FROM bronze.raw_eco2mix
    ORDER BY loaded_at DESC
    LIMIT 1
)
INSERT INTO silver.eco2mix_national (
    date_heure, date_releve, heure_releve, perimetre, nature,
    consommation, prevision_j1, prevision_j,
    fioul, charbon, gaz, nucleaire, eolien, solaire,
    hydraulique, pompage, bioenergies,
    ech_physiques, taux_co2, extraction_id, loaded_at
)
SELECT DISTINCT ON (date_heure::TIMESTAMPTZ)
    date_heure::TIMESTAMPTZ,
    date::DATE,
    heure::TIME,
    TRIM(perimetre),
    TRIM(nature),
    consommation::INTEGER,
    prevision_j1::INTEGER,
    prevision_j::INTEGER,
    fioul::INTEGER,
    charbon::INTEGER,
    gaz::INTEGER,
    nucleaire::INTEGER,
    eolien::INTEGER,
    solaire::INTEGER,
    hydraulique::INTEGER,
    pompage::INTEGER,
    bioenergies::INTEGER,
    ech_physiques::INTEGER,
    taux_co2::INTEGER,
    extraction_id::UUID,
    loaded_at::TIMESTAMP
FROM bronze.raw_eco2mix
WHERE extraction_id = (SELECT extraction_id FROM latest_snapshot)
  AND date_heure IS NOT NULL
ORDER BY date_heure::TIMESTAMPTZ, loaded_at DESC
ON CONFLICT (date_heure) DO UPDATE SET
    consommation  = EXCLUDED.consommation,
    prevision_j1  = EXCLUDED.prevision_j1,
    prevision_j   = EXCLUDED.prevision_j,
    fioul         = EXCLUDED.fioul,
    charbon       = EXCLUDED.charbon,
    gaz           = EXCLUDED.gaz,
    nucleaire     = EXCLUDED.nucleaire,
    eolien        = EXCLUDED.eolien,
    solaire       = EXCLUDED.solaire,
    hydraulique   = EXCLUDED.hydraulique,
    pompage       = EXCLUDED.pompage,
    bioenergies   = EXCLUDED.bioenergies,
    ech_physiques = EXCLUDED.ech_physiques,
    taux_co2      = EXCLUDED.taux_co2,
    extraction_id = EXCLUDED.extraction_id,
    loaded_at     = EXCLUDED.loaded_at;