import os
import pandas as pd
import matplotlib.pyplot as plt

# Project folders
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "tractor_dataset.csv")
CHARTS_DIR = os.path.join(BASE_DIR, "charts")

os.makedirs(CHARTS_DIR, exist_ok=True)

# Load dataset
df = pd.read_csv(DATA_FILE)

# Required columns
required_columns = ["Brand", "Year", "Condition", "Price (PKR)"]

for column in required_columns:
    if column not in df.columns:
        raise ValueError(f"Dataset mein '{column}' column nahi mila.")

# Clean data
df["Price (PKR)"] = pd.to_numeric(
    df["Price (PKR)"], errors="coerce"
)

df["Year"] = pd.to_numeric(
    df["Year"], errors="coerce"
)

df = df.dropna(subset=required_columns)

# Common chart style
plt.rcParams["figure.figsize"] = (10, 6)
plt.rcParams["axes.titlesize"] = 16
plt.rcParams["axes.labelsize"] = 12


# 1. Brand Count
plt.figure()
df["Brand"].value_counts().plot(
    kind="bar",
    color="#159B65"
)
plt.title("Tractor Distribution by Brand")
plt.xlabel("Brand")
plt.ylabel("Number of Tractors")
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "brand_count.png"))
plt.close()


# 2. Average Brand Price
plt.figure()
df.groupby("Brand")["Price (PKR)"].mean().sort_values(
    ascending=False
).plot(
    kind="bar",
    color="#D6A72C"
)
plt.title("Average Resale Price by Brand")
plt.xlabel("Brand")
plt.ylabel("Average Price (PKR)")
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "brand_average_price.png"))
plt.close()


# 3. Price by Condition
plt.figure()
df.groupby("Condition")["Price (PKR)"].mean().plot(
    kind="bar",
    color="#2789A8"
)
plt.title("Average Price by Tractor Condition")
plt.xlabel("Condition")
plt.ylabel("Average Price (PKR)")
plt.xticks(rotation=20)
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "condition_price.png"))
plt.close()


# 4. Year-wise Price Trend
year_data = df.groupby("Year")["Price (PKR)"].mean().sort_index()

plt.figure()
plt.plot(
    year_data.index,
    year_data.values,
    marker="o",
    linewidth=2,
    color="#159B65"
)
plt.title("Tractor Resale Price Trend by Manufacturing Year")
plt.xlabel("Manufacturing Year")
plt.ylabel("Average Price (PKR)")
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "year_price_trend.png"))
plt.close()


# Market summary
print("\n========== TRACTOR MARKET INTELLIGENCE ==========")

print("Total tractors:", len(df))
print("Total brands:", df["Brand"].nunique())
print("Average market price: PKR", round(df["Price (PKR)"].mean()))

brand_prices = df.groupby("Brand")["Price (PKR)"].mean()

print("\nAverage price by brand:")
print(brand_prices.sort_values(ascending=False))

print("\nMost expensive average-price brand:")
print(brand_prices.idxmax())

print("\nLowest average-price brand:")
print(brand_prices.idxmin())

print("\nAll market analysis charts generated successfully!")
print("Charts folder:", CHARTS_DIR)