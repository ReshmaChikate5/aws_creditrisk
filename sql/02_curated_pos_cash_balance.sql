DROP TABLE IF EXISTS credit_risk.pos_cash_balance;

CREATE TABLE credit_risk.pos_cash_balance
WITH (
    format = 'PARQUET',
    parquet_compression = 'SNAPPY',
    external_location = 's3://cr-reshma-431683481500-ap-southeast-2-an/curated/pos_cash_balance/'
) AS
SELECT
    TRY_CAST("sk_id_prev" AS bigint) AS "sk_id_prev",
    TRY_CAST("sk_id_curr" AS bigint) AS "sk_id_curr",
    TRY_CAST("months_balance" AS double) AS "months_balance",
    TRY_CAST("cnt_instalment" AS double) AS "cnt_instalment",
    TRY_CAST("cnt_instalment_future" AS double) AS "cnt_instalment_future",
    NULLIF("name_contract_status", '') AS "name_contract_status",
    TRY_CAST("sk_dpd" AS double) AS "sk_dpd",
    TRY_CAST("sk_dpd_def" AS double) AS "sk_dpd_def"
FROM credit_risk.raw_pos_cash_balance;
