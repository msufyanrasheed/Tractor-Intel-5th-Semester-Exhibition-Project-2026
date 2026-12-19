"""
Multiple Linear Regression - Tractor Resale Price Prediction
-------------------------------------------------------------
Final model : Multiple Linear Regression (used by the web app)
Reference   : Decision Tree and Random Forest are trained only to compare.

Run:  python train_model.py
Output: best_tractor_model.pkl, model_info.json, charts/actual_vs_predicted.png
"""
import json
import os

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.tree import DecisionTreeRegressor

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(BASE_DIR, "charts"), exist_ok=True)

# 1. Load data
df = pd.read_csv(os.path.join(BASE_DIR, "tractor_dataset.csv"))
MIN_PRICE = int(df["Price (PKR)"].min())  # market floor in the data (PKR 350,000)

# 2. Features (independent variables) and target (dependent variable)
numeric_features = ["Year", "HP", "Hours"]
categorical_features = ["Brand", "Model", "Condition", "Trans", "Location"]
X = df[numeric_features + categorical_features]
y = df["Price (PKR)"]

# 3. Preprocessing: fill missing values, one-hot encode text columns
preprocessor = ColumnTransformer([
    ("num", SimpleImputer(strategy="median"), numeric_features),
    ("cat", Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore")),
    ]), categorical_features),
])

# 4. Train / test split (80 / 20)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)


def evaluate(pipeline):
    pred = np.clip(pipeline.predict(X_test), MIN_PRICE, None)
    return pred, {
        "mae": float(mean_absolute_error(y_test, pred)),
        "rmse": float(mean_squared_error(y_test, pred) ** 0.5),
        "r2": float(r2_score(y_test, pred)),
    }


# 5. Final model: Multiple Linear Regression
final = Pipeline([("preprocessor", preprocessor), ("model", LinearRegression())])
final.fit(X_train, y_train)
pred, scores = evaluate(final)

print("\n========== MULTIPLE LINEAR REGRESSION (FINAL MODEL) ==========")
print(f"Training rows : {len(X_train)}   Test rows : {len(X_test)}")
print(f"MAE  : {scores['mae']:,.0f} PKR")
print(f"RMSE : {scores['rmse']:,.0f} PKR")
print(f"R2   : {scores['r2']:.4f}")

# 6. Coefficients - what each factor does to the price
names = final.named_steps["preprocessor"].get_feature_names_out()
coefs = pd.Series(final.named_steps["model"].coef_, index=names)
print("\nNumeric factor coefficients (PKR change per unit):")
for key in ["num__Year", "num__HP", "num__Hours"]:
    print(f"  {key.split('__')[1]:<6}: {coefs[key]:>12,.1f}")
print(f"  Intercept: {final.named_steps['model'].intercept_:,.0f}")

# 7. Reference comparison (not used by the app)
print("\n========== REFERENCE COMPARISON ==========")
comparison = {"Linear Regression": scores}
for name, reg in [("Decision Tree", DecisionTreeRegressor(random_state=42)),
                  ("Random Forest", RandomForestRegressor(n_estimators=200, random_state=42))]:
    p = Pipeline([("preprocessor", preprocessor), ("model", reg)]).fit(X_train, y_train)
    comparison[name] = evaluate(p)[1]
for name, s in comparison.items():
    print(f"{name:<18} MAE {s['mae']:>10,.0f}   RMSE {s['rmse']:>10,.0f}   R2 {s['r2']:.4f}")

# 8. Actual vs predicted chart
plt.figure(figsize=(7, 6))
plt.scatter(y_test, pred, alpha=0.5, color="#1F5C3F", s=18)
lim = [y.min(), y.max()]
plt.plot(lim, lim, color="#E5AA24", linewidth=2, label="Perfect prediction")
plt.xlabel("Actual price (PKR)")
plt.ylabel("Predicted price (PKR)")
plt.title("Multiple Linear Regression: actual vs predicted")
plt.legend()
plt.tight_layout()
plt.savefig(os.path.join(BASE_DIR, "charts", "actual_vs_predicted.png"), dpi=120)
plt.close()

# 9. Save model and its scores
joblib.dump(final, os.path.join(BASE_DIR, "best_tractor_model.pkl"))
info = {
    "name": "Multiple Linear Regression",
    "features": numeric_features + categorical_features,
    "train_rows": int(len(X_train)), "test_rows": int(len(X_test)),
    "min_price": MIN_PRICE, **scores,
    "comparison": comparison,
}
with open(os.path.join(BASE_DIR, "model_info.json"), "w") as f:
    json.dump(info, f, indent=2)
print("\nSaved: best_tractor_model.pkl, model_info.json, charts/actual_vs_predicted.png")
