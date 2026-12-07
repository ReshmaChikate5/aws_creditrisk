from pathlib import Path
import duckdb

sample,raw=Path("data/sample"),Path("data/raw")

FILES={
    "application_train":sample/"application_train_sample.csv",
    "bureau":sample/"bureau_sample.csv",
    "bureau_balance":sample/"bureau_balance_sample.csv",
    "credit_card_balance":sample/"credit_card_balance_sample.csv",
    "installments_payments":sample/"installments_payments_sample.csv",
    "pos_cash_balance":sample/"POS_CASH_balance_sample.csv",
    "previous_application":sample/"previous_application_sample.csv",
    "application_test":raw/"application_test.csv"
}

con=duckdb.connect()
con.execute("CREATE schema IF NOT EXISTS credit_risk;")

for table , path in FILES.items():
    limit="LIMIT 2000" if table=="application_test" else ""
    con.execute(f"CREATE TABLE credit_risk.{table} AS SELECT * FROM read_csv_auto('{path}',normalize_names=true,sample_size=-1){limit}")
    if table == "application_train":
        con.execute("ALTER TABLE credit_risk.application_train RENAME COLUMN _target TO target")

df=con.execute(open("sql/04_features_select.sql").read()).df()
Path("data/local/features").mkdir(parents=True, exist_ok=True)
df.to_parquet("data/local/features/applicant_features.parquet", index=False)
print(df.shape, df['split'].value_counts().to_dict())