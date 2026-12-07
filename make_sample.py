import pandas as pd
import numpy as np
from pathlib import Path

raw, out = Path("data/raw"), Path("data/sample")
out.mkdir(exist_ok=True, parents=True)
app=pd.read_csv(raw/"application_train.csv")
ids=app.sample(frac=0.05, random_state=42)["SK_ID_CURR"]
app[app["SK_ID_CURR"].isin(ids)].to_csv(out/"application_train_sample.csv", index=False)

for name in ["bureau","previous_application","POS_CASH_balance", "credit_card_balance", "installments_payments"]:
    df=pd.read_csv(raw/f"{name}.csv")
    df[df["SK_ID_CURR"].isin(ids)].to_csv(out/f"{name}_sample.csv", index=False)

bureau_ids=pd.read_csv(raw/"bureau.csv")[["SK_ID_CURR","SK_ID_BUREAU"]]

bb=pd.read_csv(raw/"bureau_balance.csv")
bb[bb.SK_ID_BUREAU.isin(bureau_ids)].to_csv(out/"bureau_balance_sample.csv", index=False)