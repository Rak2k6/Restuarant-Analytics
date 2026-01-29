import sys
import os

# Ensure we can find the module
sys.path.append(os.getcwd())
from prediction_engine import PredictionEngine

def main():
    print("Initializing Engine...")
    current_dir = os.path.dirname(os.path.abspath(__file__))
    engine = PredictionEngine(data_dir=current_dir)
    
    print("\n1. Testing Ingredient Forecast...")
    try:
        ing_forecast = engine.predict_ingredients_next_7_days()
        print(f"Forecast Rows: {len(ing_forecast)}")
        if ing_forecast:
            print("Sample:", ing_forecast[0])
            
            # Sanity Check: Ingredient qty > 0
            if ing_forecast[0]['ingredient_qty'] > 0:
                print("✅ Ingredient Qty looks valid.")
            else:
                print("⚠️ Warning: Ingredient Qty is 0.")
    except Exception as e:
        print(f"❌ Forecast Failed: {e}")
        import traceback
        traceback.print_exc()

    print("\n2. Testing Ingredient Restock...")
    try:
        plan = engine.generate_ingredient_restock_plan()
        print(f"Restock Plan Rows: {len(plan)}")
        if plan:
            print("Sample:", plan[0])
            
            reorder_needed_count = len([x for x in plan if x['reorder_needed']])
            print(f"Items needing reorder: {reorder_needed_count}")
            print("✅ Restock logic ran successfully.")
            
    except Exception as e:
        print(f"❌ Restock Failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
