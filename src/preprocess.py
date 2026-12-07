import json, os, subprocess, sys

try:

    import pyarrow #noqa: F401

except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "pyarrow"])

from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split

IN= Path(os.environ.get("PROC_INPUT", "/opt/ml/processing/input"))   #SageMaker's folders by default,
OUT= Path(os.environ.get("PROC_OUT", "/opt/ml/processing"))  # your own folder when testing locally

df=pd.read_parquet(IN)

# reads every Parquet file in the folder
labeled = df[df["split"] == "train"].copy()
scoring = df[df["split"] == "test"].copy()

EXCLUDE = ["split", "sk_id_curr", "target", "audit_gender"]  # gender stays out of the model for fairness reasons

feature_cols = [c for c in labeled.columns if c not in EXCLUDE]


cat_cols = [c for c in feature_cols if not pd.api.types.is_numeric_dtype(labeled [c])]

train, rest = train_test_split(labeled, test_size=0.30, stratify=labeled ["target"], random_state=42)

val, holdout = train_test_split(rest, test_size=0.50, stratify=rest["target"], random_state=42)

mapping={c: {v: i for i, v in enumerate (sorted (train[c].dropna().unique()))} for c in cat_cols}

def encode(frame):
    out=frame.copy()
    for c in cat_cols:
        out[c] = out[c].map(mapping [c]).astype("float64") #unseen or missing values become NaN
    return out

sets = {"train": (train, ["target"] +feature_cols),
"validation": (val, ["target"] + feature_cols),
"holdout": (holdout, ["target", "sk_id_curr", "audit_gender"] + feature_cols),
"scoring": (scoring, ["sk_id_curr"] + feature_cols),
}

for name, (frame, cols) in sets.items():
    folder = OUT / name
    folder.mkdir(parents=True, exist_ok=True)
    encode(frame)[cols].to_csv(folder / f"{name}.csv", index=False)

(OUT / "meta").mkdir(parents=True,exist_ok=True)

json.dump({"feature_cols": feature_cols,"cat_cols": cat_cols, "mapping": mapping}, open(OUT / "meta" / "encoder.json", "w"))

print({k: len(v[0]) for k, v in sets.items()})