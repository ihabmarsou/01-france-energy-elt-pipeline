CREATE TABLE IF NOT EXISTS silver.parc_production (
    annee                  INTEGER PRIMARY KEY,
    parc_nucleaire         NUMERIC(12, 2),
    parc_thermique_fossile NUMERIC(12, 2),
    parc_fioul             NUMERIC(12, 2),
    parc_charbon           NUMERIC(12, 2),
    parc_gaz               NUMERIC(12, 2),
    parc_hydraulique       NUMERIC(12, 2),
    parc_solaire           NUMERIC(12, 2),
    parc_eolien            NUMERIC(12, 2),
    parc_bioenergie        NUMERIC(12, 2),
    extraction_id          UUID NOT NULL,
    loaded_at              TIMESTAMP NOT NULL
);

WITH latest_snapshot AS (
    SELECT extraction_id
    FROM bronze.raw_parc_production
    ORDER BY loaded_at DESC
    LIMIT 1
)
INSERT INTO silver.parc_production (
    annee, parc_nucleaire, parc_thermique_fossile,
    parc_fioul, parc_charbon, parc_gaz,
    parc_hydraulique, parc_solaire, parc_eolien,
    parc_bioenergie, extraction_id, loaded_at
)
SELECT DISTINCT ON (annee::INTEGER)
    annee::INTEGER,
    REPLACE(NULLIF(NULLIF(TRIM(parc_nucleaire::TEXT), 'NC'), ''), ',', '.')::NUMERIC(12, 2),
    REPLACE(NULLIF(NULLIF(TRIM(parc_thermique_fossile::TEXT), 'NC'), ''), ',', '.')::NUMERIC(12, 2),
    REPLACE(NULLIF(NULLIF(TRIM(parc_fioul::TEXT), 'NC'), ''), ',', '.')::NUMERIC(12, 2),
    REPLACE(NULLIF(NULLIF(TRIM(parc_charbon::TEXT), 'NC'), ''), ',', '.')::NUMERIC(12, 2),
    REPLACE(NULLIF(NULLIF(TRIM(parc_gaz::TEXT), 'NC'), ''), ',', '.')::NUMERIC(12, 2),
    REPLACE(NULLIF(NULLIF(TRIM(parc_hydraulique::TEXT), 'NC'), ''), ',', '.')::NUMERIC(12, 2),
    REPLACE(NULLIF(NULLIF(TRIM(parc_solaire::TEXT), 'NC'), ''), ',', '.')::NUMERIC(12, 2),
    REPLACE(NULLIF(NULLIF(TRIM(parc_eolien::TEXT), 'NC'), ''), ',', '.')::NUMERIC(12, 2),
    REPLACE(NULLIF(NULLIF(TRIM(parc_bioenergie::TEXT), 'NC'), ''), ',', '.')::NUMERIC(12, 2),
    extraction_id::UUID,
    loaded_at::TIMESTAMP
FROM bronze.raw_parc_production
WHERE extraction_id = (SELECT extraction_id FROM latest_snapshot)
  AND annee IS NOT NULL
ORDER BY annee::INTEGER, loaded_at DESC
ON CONFLICT (annee) DO UPDATE SET
    parc_nucleaire         = EXCLUDED.parc_nucleaire,
    parc_thermique_fossile = EXCLUDED.parc_thermique_fossile,
    parc_fioul             = EXCLUDED.parc_fioul,
    parc_charbon           = EXCLUDED.parc_charbon,
    parc_gaz               = EXCLUDED.parc_gaz,
    parc_hydraulique       = EXCLUDED.parc_hydraulique,
    parc_solaire           = EXCLUDED.parc_solaire,
    parc_eolien            = EXCLUDED.parc_eolien,
    parc_bioenergie        = EXCLUDED.parc_bioenergie,
    extraction_id          = EXCLUDED.extraction_id,
    loaded_at              = EXCLUDED.loaded_at;