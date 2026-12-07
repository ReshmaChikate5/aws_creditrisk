DROP TABLE IF EXISTS credit_risk.applicant_features;
CREATE TABLE credit_risk.applicant_features
WITH (format='PARQUET', parquet_compression='SNAPPY',external_location='s3://cr-reshma-431683481500-ap-southeast-2-an/features/applicant_features/') AS
WITH app AS (
    SELECT
        'train' AS split,
        sk_id_curr,
        CAST(train.target AS integer) AS target,
        code_gender AS audit_gender,
        name_contract_type,
        flag_own_car,
        flag_own_realty,
        cnt_children,
        amt_income_total,
        amt_credit,
        amt_annuity,
        amt_goods_price,
        name_income_type,
        name_education_type,
        name_family_status,
        name_housing_type,
        occupation_type,
        organization_type,
        cnt_fam_members,
        region_rating_client,
        days_birth,
        days_employed,
        days_registration,
        days_id_publish,
        days_last_phone_change,
        ext_source_1,
        ext_source_2,
        ext_source_3,
        amt_req_credit_bureau_hour,
        amt_req_credit_bureau_day,
        amt_req_credit_bureau_week,
        amt_req_credit_bureau_mon,
        amt_req_credit_bureau_qrt,
        amt_req_credit_bureau_year
    FROM credit_risk.application_train AS train

    UNION ALL

    SELECT
        'test' AS split,
        sk_id_curr,
        CAST(NULL AS integer) AS target,
        code_gender AS audit_gender,
        name_contract_type,
        flag_own_car,
        flag_own_realty,
        cnt_children,
        amt_income_total,
        amt_credit,
        amt_annuity,
        amt_goods_price,
        name_income_type,
        name_education_type,
        name_family_status,
        name_housing_type,
        occupation_type,
        organization_type,
        cnt_fam_members,
        region_rating_client,
        days_birth,
        days_employed,
        days_registration,
        days_id_publish,
        days_last_phone_change,
        ext_source_1,
        ext_source_2,
        ext_source_3,
        amt_req_credit_bureau_hour,
        amt_req_credit_bureau_day,
        amt_req_credit_bureau_week,
        amt_req_credit_bureau_mon,
        amt_req_credit_bureau_qrt,
        amt_req_credit_bureau_year
    FROM credit_risk.application_test
),
app2 AS (
    SELECT
        app.*,
        amt_credit / NULLIF(amt_income_total, 0) AS credit_to_income_ratio,
        amt_annuity / NULLIF(amt_income_total, 0) AS annuity_to_income_ratio,
        amt_credit / NULLIF(amt_annuity, 0) AS credit_term_months,
        -days_birth / 365.25 AS age_years,
        CASE
            WHEN days_employed = 365243 THEN NULL
            ELSE -days_employed / 365.25
        END AS employed_years,
        (
            COALESCE(ext_source_1, 0)
            + COALESCE(ext_source_2, 0)
            + COALESCE(ext_source_3, 0)
        ) / NULLIF(
            (CASE WHEN ext_source_1 IS NULL THEN 0 ELSE 1 END)
            + (CASE WHEN ext_source_2 IS NULL THEN 0 ELSE 1 END)
            + (CASE WHEN ext_source_3 IS NULL THEN 0 ELSE 1 END),
            0
        ) AS ext_source_mean
    FROM app
),
bb AS (
    SELECT
        sk_id_bureau,
        COUNT(*) AS bb_months,
        AVG(CASE WHEN status IN ('1', '2', '3', '4', '5') THEN 1.0 ELSE 0.0 END) AS bb_late_share
    FROM credit_risk.bureau_balance
    GROUP BY sk_id_bureau
),
bur AS (
    SELECT
        b.sk_id_curr,
        COUNT(*) AS bureau_n_credits,
        SUM(CASE WHEN b.credit_active = 'Active' THEN 1 ELSE 0 END) AS bureau_n_active,
        SUM(b.amt_credit_sum) AS bureau_credit_sum,
        SUM(b.amt_credit_sum_debt) AS bureau_debt_sum,
        SUM(b.amt_credit_sum_debt) / NULLIF(SUM(b.amt_credit_sum), 0) AS bureau_debt_ratio,
        MAX(b.amt_credit_max_overdue) AS bureau_max_overdue,
        AVG(b.days_credit) AS bureau_avg_days_credit,
        SUM(COALESCE(bb.bb_months, 0)) AS bureau_balance_months,
        AVG(bb.bb_late_share) AS bureau_avg_late_share,
        MAX(bb.bb_late_share) AS bureau_max_late_share
    FROM credit_risk.bureau AS b
    LEFT JOIN bb ON b.sk_id_bureau = bb.sk_id_bureau
    GROUP BY b.sk_id_curr
),
prev AS (
    SELECT
        sk_id_curr,
        COUNT(*) AS prev_n,
        SUM(CASE WHEN name_contract_status = 'Approved' THEN 1 ELSE 0 END) AS prev_n_approved,
        AVG(CASE WHEN name_contract_status = 'Refused' THEN 1.0 ELSE 0.0 END) AS prev_refused_share,
        AVG(amt_application) AS prev_avg_application,
        AVG(amt_credit / NULLIF(amt_application, 0)) AS prev_credit_to_application,
        MIN(days_decision) AS prev_oldest_decision_days
    FROM credit_risk.previous_application
    GROUP BY sk_id_curr
),
inst AS (
    SELECT
        sk_id_curr,
        COUNT(*) AS inst_n,
        AVG(CASE WHEN days_entry_payment IS NULL OR days_entry_payment > days_instalment
            THEN 1.0 ELSE 0.0 END) AS inst_late_share,
        AVG(days_entry_payment - days_instalment) AS inst_avg_days_late,
        SUM(amt_payment) / NULLIF(SUM(amt_instalment), 0) AS inst_paid_ratio
    FROM credit_risk.installments_payments
    GROUP BY sk_id_curr
),
pos AS (
    SELECT
        sk_id_curr,
        COUNT(*) AS pos_n_months,
        AVG(sk_dpd) AS pos_avg_dpd,
        MAX(sk_dpd_def) AS pos_max_dpd_def
    FROM credit_risk.pos_cash_balance
    GROUP BY sk_id_curr
),
cc AS (
    SELECT
        sk_id_curr,
        AVG(amt_balance / NULLIF(amt_credit_limit_actual, 0)) AS cc_avg_utilization,
        MAX(sk_dpd) AS cc_max_dpd,
        AVG(amt_drawings_current) AS cc_avg_drawings
    FROM credit_risk.credit_card_balance
    GROUP BY sk_id_curr
)
SELECT
    sk_id_curr,
    app2.split,
    app2.target,
    app2.audit_gender,
    app2.name_contract_type,
    app2.flag_own_car,
    app2.flag_own_realty,
    app2.cnt_children,
    app2.amt_income_total,
    app2.amt_credit,
    app2.amt_annuity,
    app2.amt_goods_price,
    app2.name_income_type,
    app2.name_education_type,
    app2.name_family_status,
    app2.name_housing_type,
    app2.occupation_type,
    app2.organization_type,
    app2.cnt_fam_members,
    app2.region_rating_client,
    app2.days_birth,
    app2.days_employed,
    app2.days_registration,
    app2.days_id_publish,
    app2.days_last_phone_change,
    app2.ext_source_1,
    app2.ext_source_2,
    app2.ext_source_3,
    app2.amt_req_credit_bureau_hour,
    app2.amt_req_credit_bureau_day,
    app2.amt_req_credit_bureau_week,
    app2.amt_req_credit_bureau_mon,
    app2.amt_req_credit_bureau_qrt,
    app2.amt_req_credit_bureau_year,
    app2.credit_to_income_ratio,
    app2.annuity_to_income_ratio,
    app2.credit_term_months,
    app2.age_years,
    app2.employed_years,
    app2.ext_source_mean,
    bur.bureau_n_credits,
    bur.bureau_n_active,
    bur.bureau_credit_sum,
    bur.bureau_debt_sum,
    bur.bureau_debt_ratio,
    bur.bureau_max_overdue,
    bur.bureau_avg_days_credit,
    bur.bureau_balance_months,
    bur.bureau_avg_late_share,
    bur.bureau_max_late_share,
    prev.prev_n,
    prev.prev_n_approved,
    prev.prev_refused_share,
    prev.prev_avg_application,
    prev.prev_credit_to_application,
    prev.prev_oldest_decision_days,
    inst.inst_n,
    inst.inst_late_share,
    inst.inst_avg_days_late,
    inst.inst_paid_ratio,
    pos.pos_n_months,
    pos.pos_avg_dpd,
    pos.pos_max_dpd_def,
    cc.cc_avg_utilization,
    cc.cc_max_dpd,
    cc.cc_avg_drawings
FROM app2
LEFT JOIN bur USING (sk_id_curr)
LEFT JOIN prev USING (sk_id_curr)
LEFT JOIN inst USING (sk_id_curr)
LEFT JOIN pos USING (sk_id_curr)
LEFT JOIN cc USING (sk_id_curr)
