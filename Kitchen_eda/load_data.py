
import pandas as pd
import os

FILE_PATH = "south_indian_restaurant_sales_50k (1).csv"

def load_dataset():
    """
    Loads the South Indian Restaurant Sales dataset.
    - Parses 'transaction_date' as datetime.
    - Returns a pandas DataFrame.
    """
    if not os.path.exists(FILE_PATH):
        raise FileNotFoundError(f"File not found: {FILE_PATH}")
    
    df = pd.read_csv(FILE_PATH)
    
    # Parse dates
    if 'transaction_date' in df.columns:
        df['transaction_date'] = pd.to_datetime(df['transaction_date'])
    
    return df

if __name__ == "__main__":
    # Test the loader
    try:
        df = load_dataset()
        print(f"Dataset loaded successfully with shape: {df.shape}")
        print(f"Date range: {df['transaction_date'].min()} to {df['transaction_date'].max()}")
        print("Columns:", df.columns.tolist())
    except Exception as e:
        print(f"Error loading dataset: {e}")
