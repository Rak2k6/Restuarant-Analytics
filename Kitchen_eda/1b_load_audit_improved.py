
import pandas as pd
import os

# Define file path
file_path = "south_indian_restaurant_sales_50k (1).csv"

if not os.path.exists(file_path):
    print(f"Error: File '{file_path}' not found.")
else:
    df = pd.read_csv(file_path)
    
    print("COLUMNS:", df.columns.tolist())
    
    # Standardize column names
    df.columns = [c.lower().replace(' ', '_') for c in df.columns]
    print("NEW COLUMNS:", df.columns.tolist())

    print("\nINFO:")
    print(df.info())
    
    # Identify date column
    date_col = None
    for col in df.columns:
        if 'date' in col:
            date_col = col
            break
    
    if date_col:
        print(f"\nFound date column: {date_col}")
        df[date_col] = pd.to_datetime(df[date_col])
        print(f"Time range: {df[date_col].min()} to {df[date_col].max()}")
    else:
        print("\nNO DATE COLUMN FOUND")

    print("\nMISSING VALUES:")
    print(df.isnull().sum())
    
    print("\nDUPLICATES:", df.duplicated().sum())

    print("\nSAMPLE ROWS:")
    print(df.head(3))
