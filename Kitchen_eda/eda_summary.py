
from load_data import load_dataset
import pandas as pd

df = load_dataset()

print("--- KEY INSIGHTS ---")
print(f"Total Revenue: {df['total_price'].sum()}")
print(f"Total Orders: {len(df)}")

print("\n--- TOP 5 ITEMS (Qty) ---")
print(df.groupby('item_name')['quantity'].sum().sort_values(ascending=False).head(5))

print("\n--- MEAL TIME ---")
print(df['meal_time'].value_counts())

print("\n--- PAYMENT MODES ---")
print(df['payment_mode'].value_counts(normalize=True))
