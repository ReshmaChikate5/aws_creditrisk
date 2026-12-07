import pandas as pd
app= pd.read_csv("data/raw/application_train.csv")
print(app.shape)
print(app["TARGET"].value_counts(normalize=True)) # share of applicants with payment difficulties
print(app.isna().mean().sort_values(ascending=False).head(10))
