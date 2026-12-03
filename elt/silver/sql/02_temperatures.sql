CREATE TABLE IF NOT EXISTS silver.temperatures_regionales (
    date_releve       DATE NOT NULL,
    code_insee_region TEXT NOT NULL,
    region            TEXT,
    tmin              NUMERIC(5, 2),
    tmax              NUMERIC(5, 2),
    tmoy              NUMERIC(5, 2),
    extraction_id     UUID NOT NULL,
    loaded_at         TIMESTAMP NOT NULL,
    PRIMARY KEY (date_releve, code_insee_region)
);

WITH latest_snapshot AS (
    SELECT extraction_id
    FROM bronze.raw_temperatures
    ORDER BY loaded_at DESC
    LIMIT 1
)
INSERT INTO silver.temperatures_regionales (
    date_releve, code_insee_region, region,
    tmin, tmax, tmoy, extraction_id, loaded_at
)
SELECT DISTINCT ON (date::DATE, TRIM(code_insee_region::TEXT))
    date::DATE,
    TRIM(code_insee_region::TEXT),
    TRIM(region),
    tmin::NUMERIC(5, 2),
    tmax::NUMERIC(5, 2),
    tmoy::NUMERIC(5, 2),
    extraction_id::UUID,
    loaded_at::TIMESTAMP
FROM bronze.raw_temperatures
WHERE extraction_id = (SELECT extraction_id FROM latest_snapshot)
  AND date IS NOT NULL
  AND code_insee_region IS NOT NULL
ORDER BY date::DATE, TRIM(code_insee_region::TEXT), loaded_at DESC
ON CONFLICT (date_releve, code_insee_region) DO UPDATE SET
    region        = EXCLUDED.region,
    tmin          = EXCLUDED.tmin,
    tmax          = EXCLUDED.tmax,
    tmoy          = EXCLUDED.tmoy,
    extraction_id = EXCLUDED.extraction_id,
    loaded_at     = EXCLUDED.loaded_at;