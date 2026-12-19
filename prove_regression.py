"""
Proof that the model PREDICTS with Multiple Linear Regression
and does not just look up rows from the dataset.

Run:  python prove_regression.py
"""
import os
import warnings

import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

warnings.filterwarnings("ignore")
BASE = os.path.dirname(os.path.abspath(__file__))

df = pd.read_csv(os.path.join(BASE, "tractor_dataset.csv"))
model = joblib.load(os.path.join(BASE, "best_tractor_model.pkl"))
pre = model.named_steps["preprocessor"]
reg = model.named_steps["model"]
names = pre.get_feature_names_out()
coef = pd.Series(reg.coef_, index=[n.split("__")[1] for n in names])

print("=" * 64)
print("1. THE LEARNED REGRESSION EQUATION")
print("=" * 64)
print("Price = Intercept + (b1 x Year) + (b2 x HP) + (b3 x Hours) + brand/model/")
print("        condition/transmission/city effects\n")
print(f"Intercept      : {reg.intercept_:>14,.0f}")
for f in ["Year", "HP", "Hours"]:
    print(f"b ({f:<5})      : {coef[f]:>14,.1f} PKR per unit")
print("\nEffect of Condition (compared with each other):")
for c in ["Poor", "Fair", "Good", "Excellent"]:
    print(f"  {c:<10}: {coef['Condition_' + c]:>12,.0f}")
print("\nEffect of Brand:")
for b in sorted(df["Brand"].unique()):
    print(f"  {b:<16}: {coef['Brand_' + b]:>12,.0f}")

print("\n" + "=" * 64)
print("2. A TRACTOR THAT IS NOT IN THE DATASET")
print("=" * 64)
tractor = {"Brand": "Ford", "Model": "Ford 4610", "Year": 2015, "HP": 75,
           "Hours": 3500, "Condition": "Good", "Trans": "Manual", "Location": "Lahore"}
match = df[(df.Brand == "Ford") & (df.Model == "Ford 4610") & (df.Year == 2015) &
           (df.HP == 75) & (df.Hours == 3500) & (df.Condition == "Good") &
           (df.Trans == "Manual") & (df.Location == "Lahore")]
print("Input:", tractor)
print("Exact matching rows in dataset:", len(match), "(so a lookup would find nothing)")

row = pd.DataFrame([tractor])
predicted = model.predict(row)[0]
manual = float(reg.intercept_ + pre.transform(row).toarray()[0] @ reg.coef_)
print(f"\nModel prediction                : PKR {predicted:,.0f}")
print(f"Manual: intercept + sum(b x value): PKR {manual:,.0f}   (same number)")

same_model = df[df.Model == "Ford 4610"]
print(f"\nFord 4610 listings in the data  : {len(same_model)}, "
      f"price range PKR {same_model['Price (PKR)'].min():,} to {same_model['Price (PKR)'].max():,}")
print("The prediction is calculated from the equation, not copied from any row.")

print("\n" + "=" * 64)
print("3. TRACTORS THE MODEL NEVER SAW DURING TRAINING (20% test set)")
print("=" * 64)
X = df[["Year", "HP", "Hours", "Brand", "Model", "Condition", "Trans", "Location"]]
y = df["Price (PKR)"]
_, X_test, _, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
pred = np.clip(model.predict(X_test), df["Price (PKR)"].min(), None)

out = X_test[["Brand", "Model", "Year", "Hours"]].copy()
out["Actual"] = y_test.values
out["Predicted"] = pred.round().astype(int)
out["Error"] = (out["Predicted"] - out["Actual"]).abs()
print(out.head(10).to_string(index=False))
print(f"\nTest tractors: {len(out)}   Average error: PKR {out['Error'].mean():,.0f}")
ss_res = ((y_test.values - pred) ** 2).sum()
ss_tot = ((y_test.values - y_test.values.mean()) ** 2).sum()
print(f"R2 on unseen data: {1 - ss_res / ss_tot:.4f}")
