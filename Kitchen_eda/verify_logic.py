import sys
import os

# Ensure we can find the module
sys.path.append(os.getcwd())

from prediction_engine import PredictionEngine

def main():
    with open("debug_output.txt", "w") as f:
        sys.stdout = f
        sys.stderr = f
        
        print(f"Current Working Directory: {os.getcwd()}")
        print("Files in CWD:", os.listdir(os.getcwd()))
        
        # Use absolute path for robustness
        current_dir = os.path.dirname(os.path.abspath(__file__))
        data_dir = current_dir
        
        print(f"Initializing Prediction Engine with data_dir: {data_dir}")
        
        expected_path = os.path.join(data_dir, "daily_item_demand_timeseries.csv")
        print(f"Expected Demand File Path: {expected_path}")
        print(f"File Exists: {os.path.exists(expected_path)}")
        
        print("Listing files in data_dir:")
        try:
            for fn in os.listdir(data_dir):
                print(f" - {fn}")
        except Exception as e:
            print(f"Error listing dir: {e}")
            
        try:
            engine = PredictionEngine(data_dir=data_dir)
            
            print("1. Testing Model Training...")
            scores = engine.train_models()
            print(f"Training complete. Models trained: {len(scores)}")
            print(f"Scores: {scores}")
            
            print("\n2. Testing Prediction...")
            forecast = engine.predict_next_7_days()
            print(f"Forecast generated for {len(forecast)} items (7 days each). Total rows: {len(forecast)}")
            print("Sample Forecast:", forecast[0] if forecast else "None")
            
            print("\n3. Testing Reorder Logic...")
            # Mock stock
            top_items = engine.get_top_items()
            stock = [{"item_name": item, "current_stock": 100} for item in top_items]
            suggestions = engine.generate_reorder_suggestions(stock)
            print(f"Reorder suggestions generated: {len(suggestions)}")
            print("Sample Suggestion:", suggestions[0] if suggestions else "None")
            
            print("\n4. Testing EDA Stats...")
            stats = engine.get_eda_stats()
            print("EDA Stats:", stats)
            
            print("\n✅ Verification SUCCESS!")
            
        except Exception as e:
            print(f"\n❌ Verification FAILED: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    main()
