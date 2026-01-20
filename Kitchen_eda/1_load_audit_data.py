
import pandas as pd
import os

# Define file path
file_path = "south_indian_restaurant_sales_50k (1).csv"

# Check if file exists
if not os.path.exists(file_path):
    print(f"Error: File '{file_path}' not found.")
else:
    print(f"Loading dataset: {file_path}")
    df = pd.read_csv(file_path)

    print("\n--- Dataset Info ---")
    print(df.info())

    print("\n--- First 5 Rows ---")
    print(df.head())

    print("\n--- Missing Values ---")
    print(df.isnull().sum())

    print("\n--- Duplicates ---")
    duplicates = df.duplicated().sum()
    print(f"Duplicate rows: {duplicates}")

    print("\n--- Summary Statistics (Numerical) ---")
    print(df.describe())

    print("\n--- Summary Statistics (Categorical) ---")
    print(df.describe(include=['O']))
    
    # Attempt to convert Date column if it exists
    if 'Date' in df.columns:
        print("\n--- Converting 'Date' column to datetime ---")
        try:
             df['Date'] = pd.to_datetime(df['Date'])
             print("Successfully converted 'Date' to datetime.")
             print(f"Date range: {df['Date'].min()} to {df['Date'].max()}")
        except Exception as e:
            print(f"Could not convert 'Date' column: {e}")
    else:
         # Check for likely candidates for date column
         print("\nWarning: 'Date' column not found directly. Checking columns...")
         for col in df.columns:
             if 'date' in col.lower():
                 print(f"Potential date column found: {col}")
