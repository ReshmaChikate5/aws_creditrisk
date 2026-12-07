import os
import os
import pandas as pd
from pathlib import Path

BUCKET=os.environ["BUCKET"]
FILES={ # table name -> original file name
    "application_train":"application_train.csv",
    "application_test":"application_test.csv",
    "bureau":"bureau.csv",
    "bureau_balance":"bureau_balance.csv",
    "credit_card_balance":"credit_card_balance.csv",
    "installments_payments":"installments_payments.csv",
    "pos_cash_balance":"POS_CASH_balance.csv",
    "previous_application":"previous_application.csv"
    }

Path("sql").mkdir(exist_ok=True)
raw_sql, curated_sql = [], []

for table, fname in FILES.items():
    df=pd.read_csv(f"data/raw/{fname}", nrows=50000)
    cols=[ c.lower() for c in df.columns ]
    raw_cols= ",\n    ".join(f"`{c}` string" for c in cols)
    raw_sql.append(
        f"CREATE EXTERNAL TABLE IF NOT EXISTS credit_risk.raw_{table}(\n{raw_cols}\n)\n"
        "ROW FORMAT SERDE 'org.apache.hadoop.hive.serde2.OpenCSVSerde'\n"
        "WITH SERDEPROPERTIES ( 'separatorChar' = ',','quoteChar' ='\"')\n"
        f"LOCATION 's3://{BUCKET}/raw/{table.lower()}/'\n"
        "TBLPROPERTIES ('skip.header.line.count'='1')"
    
    )
    selects=[]
    for orig, c in zip(df.columns,cols):
        if c.startswith("sk_id"):
            selects.append(f'TRY_CAST("{c}" AS bigint) AS "{c}"')
        elif pd.api.types.is_numeric_dtype(df[orig]):
            selects.append(f'TRY_CAST("{c}" AS double) AS "{c}"')
        else:
            selects.append(f'NULLIF("{c}", \'\') AS "{c}"')
    curated_sql.append(f"DROP TABLE IF EXISTS credit_risk.{table};\n")
    curated_sql.append(
        f"CREATE TABLE credit_risk.{table}\n"
        f"WITH (format='PARQUET', parquet_compression='SNAPPY',"
        f"external_location='s3://{BUCKET}/curated/{table}/') AS\n"
        f"SELECT {', '.join(selects)}\n FROM credit_risk.raw_{table}"
    )

Path("sql/01_raw_tables.sql").write_text(
    "CREATE DATABASE IF NOT EXISTS credit_risk;\n\n"
    + ";\n\n".join(raw_sql)
    + ";\n"
)
Path("sql/02_curated_tables.sql").write_text(";\n\n".join(curated_sql)+";\n")