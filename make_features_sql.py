import os
body=open("sql/04_features_select.sql").read()
ctas=(
    "DROP TABLE IF EXISTS credit_risk.applicant_features;\n"
    "CREATE TABLE credit_risk.applicant_features\n"
    "WITH (format='PARQUET', parquet_compression='SNAPPY',"
    f"external_location='s3://{os.environ['BUCKET']}/features/applicant_features/') AS\n"
    + body
)
open("sql/04_features.sql", "w").write(ctas)
print(ctas[:420])