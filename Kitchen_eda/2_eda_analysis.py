
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
from load_data import load_dataset

# Set style
sns.set(style="whitegrid")
output_dir = "plots"
if not os.path.exists(output_dir):
    os.makedirs(output_dir)

def run_eda():
    print("Loading data...")
    df = load_dataset()
    
    # 1. Daily Sales Trend
    print("Analyzing Daily Sales Trends...")
    daily_sales = df.groupby('transaction_date')['total_price'].sum().reset_index()
    
    plt.figure(figsize=(12, 6))
    sns.lineplot(data=daily_sales, x='transaction_date', y='total_price', marker='o')
    plt.title('Daily Revenue Trend')
    plt.xlabel('Date')
    plt.ylabel('Total Revenue')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(f"{output_dir}/daily_revenue_trend.png")
    plt.close()
    
    print(f"Total Revenue: {daily_sales['total_price'].sum()}")
    print(f"Average Daily Revenue: {daily_sales['total_price'].mean():.2f}")

    # 2. Sales by Category
    print("Analyzing Categories...")
    category_sales = df.groupby('item_category')['total_price'].sum().sort_values(ascending=False).reset_index()
    
    plt.figure(figsize=(10, 6))
    sns.barplot(data=category_sales, x='total_price', y='item_category', palette='viridis')
    plt.title('Total Revenue by Category')
    plt.xlabel('Revenue')
    plt.tight_layout()
    plt.savefig(f"{output_dir}/revenue_by_category.png")
    plt.close()
    
    print("\nTop Categories by Revenue:")
    print(category_sales.head())

    # 3. Top 10 Items by Quantity
    print("Analyzing Top Items...")
    top_items = df.groupby('item_name')['quantity'].sum().sort_values(ascending=False).head(10).reset_index()
    
    plt.figure(figsize=(12, 6))
    sns.barplot(data=top_items, x='quantity', y='item_name', palette='magma')
    plt.title('Top 10 Most Sold Items (Quantity)')
    plt.xlabel('Total Quantity Sold')
    plt.tight_layout()
    plt.savefig(f"{output_dir}/top_10_items_qty.png")
    plt.close()
    
    print("\nTop 10 Items by Quantity:")
    print(top_items)

    # 4. Meal Time Analysis
    print("Analyzing Meal Times...")
    meal_time_counts = df['meal_time'].value_counts().reset_index()
    meal_time_counts.columns = ['meal_time', 'count']
    
    plt.figure(figsize=(8, 5))
    sns.barplot(data=meal_time_counts, x='meal_time', y='count', palette='coolwarm')
    plt.title('Transactions by Meal Time')
    plt.tight_layout()
    plt.savefig(f"{output_dir}/meal_time_distribution.png")
    plt.close()
    
    print("\nMeal Time Distribution:")
    print(meal_time_counts)

    # 5. Payment Mode Analysis
    print("Analyzing Payment Modes...")
    payment_counts = df['payment_mode'].value_counts().reset_index()
    payment_counts.columns = ['payment_mode', 'count']
    
    plt.figure(figsize=(8, 5))
    sns.barplot(data=payment_counts, x='payment_mode', y='count', palette='pastel')
    plt.title('Payment Mode Distribution')
    plt.tight_layout()
    plt.savefig(f"{output_dir}/payment_mode_distribution.png")
    plt.close()

    print("\nPayment Mode Distribution:")
    print(payment_counts)
    
    print(f"\nPlots saved to {os.path.abspath(output_dir)}")

if __name__ == "__main__":
    run_eda()
