import pandas as pd
from tabulate import tabulate

df = pd.read_csv("tractor_dataset.csv")

print("\n========== COMPLETE TRACTOR DATASET ==========\n")

print(tabulate(
    df,
    headers="keys",
    tablefmt="grid",
    showindex=False
))

print("\n==============================================")
print("Total Tractors:", len(df))
print("Total Columns:", len(df.columns))