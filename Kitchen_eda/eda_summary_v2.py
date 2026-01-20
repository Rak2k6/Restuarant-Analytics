
from load_data import load_dataset
import pandas as pd

df = load_dataset()

with open("summary_utf8.txt", "w", encoding="utf-8") as f:
    f.write("--- KEY INSIGHTS ---\n")
    f.write(f"Total Revenue: {df['total_price'].sum()}\n")
    f.write(f"Total Orders: {len(df)}\n")

    f.write("\n--- TOP 5 ITEMS (Qty) ---\n")
    top_items = df.groupby('item_name')['quantity'].sum().sort_values(ascending=False).head(5)
    f.write(top_items.to_string() + "\n")

    f.write("\n--- MEAL TIME ---\n")
    f.write(df['meal_time'].value_counts().to_string() + "\n")

    f.write("\n--- PAYMENT MODES ---\n")
    f.write(df['payment_mode'].value_counts(normalize=True).to_string() + "\n")

print("Summary written to summary_utf8.txt")
