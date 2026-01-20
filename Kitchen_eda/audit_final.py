
from load_data import load_dataset

def run_audit():
    print("Running Final Data Audit...")
    df = load_dataset()
    
    print("\n--- SHAPE ---")
    print(df.shape)
    
    print("\n--- MISSING VALUES ---")
    missing = df.isnull().sum()
    print(missing[missing > 0])
    if missing.sum() == 0:
        print("No missing values found.")
        
    print("\n--- DUPLICATES ---")
    dupes = df.duplicated().sum()
    print(f"Duplicate rows: {dupes}")
    
    print("\n--- NUMERICAL STATS ---")
    print(df.describe())
    
    print("\n--- CATEGORICAL STATS ---")
    print(df.describe(include=['O']))

    print("\n--- DATE RANGE ---")
    print(f"Start: {df['transaction_date'].min()}")
    print(f"End:   {df['transaction_date'].max()}")

if __name__ == "__main__":
    run_audit()
