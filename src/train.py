import argparse, json, os, shutil
import pandas as pd
import xgboost as xgb

from sklearn.metrics import roc_auc_score, average_precision_score

def load(channel):
    folder=os.environ [f"SM_CHANNEL_{channel.upper()}"]
    files=[os.path.join(folder, f) for f in os.listdir(folder)if f.endswith(".csv")]
    return pd.concat([pd.read_csv(f) for f in files])

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--max_depth", type=int, default=5)
    p.add_argument("--eta", type=float, default=0.05)
    p.add_argument("--subsample", type=float, default=0.8)
    p.add_argument("--colsample_bytree", type=float, default=0.6)
    p.add_argument("--min_child_weight",type=float, default=5)
    p.add_argument("--reg_lambda",type=float, default=5)
    p.add_argument("--num_round", type=int,default=800)
    p.add_argument("--early_stopping_rounds", type=int, default=50)
    a = p.parse_args()

    meta_dir = os.environ ["SM_CHANNEL_META"]

    feats =json.load(open(os.path.join(meta_dir, "encoder.json"))) ["feature_cols"]

    train, val=load("train"), load("validation")

    dtrain = xgb.DMatrix (train [feats], label=train["target"])

    dval = xgb.DMatrix (val [feats], label=val ["target"])

    params = {"objective": "binary:logistic", "eval_metric": ["aucpr", "auc"], # early stopping uses the last one
    "tree_method": "hist",

    "max_depth": a.max_depth, "eta": a.eta,

    "subsample": a.subsample,

    "colsample_bytree": a.colsample_bytree, "min_child_weight":a.min_child_weight, "lambda": a.reg_lambda}
    booster = xgb.train (params, dtrain,num_boost_round=a.num_round,evals=[(dtrain,
"train"), (dval, "validation")],
early_stopping_rounds=a.early_stopping_rounds, verbose_eval=25)

    pred = booster.predict(dval, iteration_range=(0, booster.best_iteration + 1))

    auc = roc_auc_score (val ["target"], pred)

    prauc = average_precision_score(val ["target"], pred)
    print(f"final-validation-auc: {auc:.6f}")
    print(f"final-validation-prauc: {prauc:.6f}")

    model_dir = os.environ ["SM_MODEL_DIR"]
    os.makedirs(model_dir, exist_ok=True)

    booster.save_model(os.path.join(model_dir, "xgboost-model.json"))
    shutil.copy(os.path.join(meta_dir, "encoder.json"), os.path.join(model_dir, "encoder.json"))
    json.dump(
        {"val_auc": auc, "val_prauc": prauc, "best_iteration": booster.best_iteration},
        open(os.path.join(model_dir, "metrics.json"), "w"),
    )
