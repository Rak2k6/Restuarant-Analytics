import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
import os
import joblib

class PredictionEngine:
    def __init__(self, data_dir="."):
        self.data_dir = data_dir
        self.models = {}
        
        # Check if dataset folder exists
        dataset_dir = os.path.join(data_dir, "dataset")
        if os.path.exists(dataset_dir):
            source_dir = dataset_dir
        else:
            source_dir = data_dir
            
        self.sales_file = os.path.join(source_dir, "sales_data.csv")
        self.demand_file = os.path.join(source_dir, "daily_item_demand_timeseries.csv")
        
        self.model_dir = os.path.join(data_dir, "models")
        
        if not os.path.exists(self.model_dir):
            os.makedirs(self.model_dir)

    def _read_dataset(self, file_path):
        try:
            return pd.read_csv(file_path, encoding='utf-8')
        except (UnicodeDecodeError, pd.errors.ParserError):
            try:
                return pd.read_csv(file_path, encoding='latin1')
            except (UnicodeDecodeError, pd.errors.ParserError):
                return pd.read_excel(file_path, engine='openpyxl')

    def _load_demand_data(self):
        if not os.path.exists(self.demand_file):
            raise FileNotFoundError(f"Demand data file not found at {self.demand_file}")
        
        df = pd.read_csv(self.demand_file)
        df["transaction_date"] = pd.to_datetime(df["transaction_date"])
        df = df.sort_values(["item_name", "transaction_date"])
        return df

    def get_top_items(self, limit=10):
        df = self._load_demand_data()
        top_items = (
            df.groupby("item_name")["daily_qty"]
            .sum()
            .sort_values(ascending=False)
            .head(limit)
            .index
            .tolist()
        )
        return top_items

    def _create_features(self, data):
        data = data.copy()
        data["day_of_week"] = data["transaction_date"].dt.dayofweek
        data["month"] = data["transaction_date"].dt.month
        data["is_weekend"] = data["day_of_week"].isin([5, 6]).astype(int)
        
        # Lag features
        data["lag_1"] = data.groupby("item_name")["daily_qty"].shift(1)
        data["lag_7"] = data.groupby("item_name")["daily_qty"].shift(7)
        
        # Rolling means
        data["rolling_mean_7"] = data.groupby("item_name")["daily_qty"].shift(1).rolling(7).mean()
        data["rolling_mean_14"] = data.groupby("item_name")["daily_qty"].shift(1).rolling(14).mean()
        
        return data

    def train_models(self):
        df = self._load_demand_data()
        top_items = self.get_top_items()
        df_top = df[df["item_name"].isin(top_items)].copy()
        
        df_feat = self._create_features(df_top)
        df_feat = df_feat.dropna().copy()
        
        scores = {}
        
        for item in top_items:
            item_df = df_feat[df_feat["item_name"] == item].copy()
            item_df = item_df.sort_values("transaction_date")
            
            # Train-test split (last 7 days as test)
            train = item_df.iloc[:-7]
            test = item_df.iloc[-7:]
            
            features = ["day_of_week", "month", "is_weekend", "lag_1", "lag_7", "rolling_mean_7", "rolling_mean_14"]
            target = "daily_qty"
            
            if len(train) == 0:
                print(f"Not enough data to train for {item}")
                continue

            X_train, y_train = train[features], train[target]
            X_test, y_test = test[features], test[target]
            
            model = RandomForestRegressor(n_estimators=200, random_state=42)
            model.fit(X_train, y_train)
            
            # Evaluate
            if len(X_test) > 0:
                preds_test = model.predict(X_test)
                mae = mean_absolute_error(y_test, preds_test)
                scores[item] = mae
            
            # Retrain on full data for future prediction
            full_X, full_y = item_df[features], item_df[target]
            model_full = RandomForestRegressor(n_estimators=200, random_state=42)
            model_full.fit(full_X, full_y)
            
            # Save model
            model_path = os.path.join(self.model_dir, f"model_{item}.joblib")
            joblib.dump(model_full, model_path)
            self.models[item] = model_full
            
        return scores

    def load_models(self):
        top_items = self.get_top_items()
        loaded_count = 0
        for item in top_items:
            model_path = os.path.join(self.model_dir, f"model_{item}.joblib")
            if os.path.exists(model_path):
                self.models[item] = joblib.load(model_path)
                loaded_count += 1
        return loaded_count > 0

    def predict_next_7_days(self):
        # Ensure models are loaded
        if not self.models:
            if not self.load_models():
                print("No models found. Training new models...")
                self.train_models()

        df = self._load_demand_data()
        df_feat = self._create_features(df) # Generate features to get latest lags/rolling
        
        forecast_days = 7
        all_forecasts = []
        features_col = ["day_of_week", "month", "is_weekend", "lag_1", "lag_7", "rolling_mean_7", "rolling_mean_14"]
        
        for item, model in self.models.items():
            item_df = df[df["item_name"] == item].sort_values("transaction_date")
            last_date = item_df["transaction_date"].max()
            future_dates = pd.date_range(last_date + pd.Timedelta(days=1), periods=forecast_days)
            
            history = item_df.copy()
            
            for future_date in future_dates:
                temp = pd.DataFrame({
                    "transaction_date": [future_date],
                    "item_name": [item]
                })
                
                temp["day_of_week"] = future_date.dayofweek
                temp["month"] = future_date.month
                temp["is_weekend"] = int(future_date.dayofweek in [5, 6])
                
                # Calculate lags/rolling based on updated history
                # This is a bit computationally expensive inside loop, but robust
                # Ideally we just update the specific values, but direct calculation is safer for consistency
                
                # To speed up, we append temp to history with dummy qty, calculate features, then predict
                
                # Simplified approach matching original script logic:
                last_qty = history["daily_qty"].iloc[-1]
                lag7_qty = history["daily_qty"].iloc[-7] if len(history) >= 7 else history["daily_qty"].mean()
                
                temp["lag_1"] = last_qty
                temp["lag_7"] = lag7_qty
                
                temp["rolling_mean_7"] = history["daily_qty"].tail(7).mean()
                temp["rolling_mean_14"] = history["daily_qty"].tail(14).mean()
                
                # Fix any NaN
                temp = temp.fillna(0) # Should be handled better in effective prod, but OK for MVP
                
                future_pred = model.predict(temp[features_col])[0]
                future_pred = max(0, round(future_pred))
                
                all_forecasts.append({
                    "item_name": item,
                    "forecast_date": future_date.strftime("%Y-%m-%d"),
                    "predicted_qty": int(future_pred)
                })
                
                # Update history
                history = pd.concat([history, pd.DataFrame({
                    "transaction_date": [future_date],
                    "item_name": [item],
                    "daily_qty": [future_pred]
                })], ignore_index=True)
                
        return all_forecasts

    def generate_reorder_suggestions(self, current_stock_list):
        # current_stock_list: list of dicts [{"item_name": "Idli", "current_stock": 50}, ...]
        forecasts = self.predict_next_7_days()
        forecast_df = pd.DataFrame(forecasts)
        
        # Calculate next 7 days total usage
        usage_df = forecast_df.groupby("item_name")["predicted_qty"].sum().reset_index()
        usage_df.rename(columns={"predicted_qty": "predicted_usage"}, inplace=True)
        
        stock_df = pd.DataFrame(current_stock_list)
        
        # Merge
        merged = stock_df.merge(usage_df, on="item_name", how="left")
        merged["predicted_usage"] = merged["predicted_usage"].fillna(0)
        
        merged["reorder_needed"] = merged["predicted_usage"] > merged["current_stock"]
        merged["suggested_reorder_qty"] = (merged["predicted_usage"] - merged["current_stock"]).clip(lower=0)
        
        return merged.to_dict(orient="records")

    # ... existing methods ...

    def save_stock_master(self, stock_list):
        """
        Saves the stock list back to CSV.
        stock_list: list of dicts
        """
        try:
            stock_file = os.path.join(os.path.dirname(self.demand_file), "ingredient_stock_master.csv")
            df = pd.DataFrame(stock_list)
            # Ensure columns order if needed, or just save
            df.to_csv(stock_file, index=False)
            return True
        except Exception as e:
            print(f"Error saving stock: {e}")
            raise e

    def save_recipe_mapping(self, mapping_list):
        """
        Saves the recipe mapping back to CSV.
        mapping_list: list of dicts
        """
        try:
            mapping_file = os.path.join(os.path.dirname(self.demand_file), "recipe_mapping_generated.csv")
            df = pd.DataFrame(mapping_list)
            df.to_csv(mapping_file, index=False)
            return True
        except Exception as e:
             print(f"Error saving mapping: {e}")
             raise e

    def predict_ingredients_next_7_days(self):
        # 1. Get Dish Forecast
        dish_forecast = self.predict_next_7_days()
        dish_df = pd.DataFrame(dish_forecast)
        
        # 2. Load Mapping
        mapping_file = os.path.join(os.path.dirname(self.demand_file), "recipe_mapping_generated.csv")
        if not os.path.exists(mapping_file):
            return []
            
        if not os.path.exists(mapping_file):
            return []
            
        mapping_df = self._read_dataset(mapping_file)

        
        # 3. Merge
        # specific dish forecast -> explode to ingredients
        merged = dish_df.merge(mapping_df, on="item_name", how="inner")
        
        # 4. Calculate Ingredient Qty
        merged["ingredient_qty"] = merged["predicted_qty"] * merged["qty_per_plate"]
        
        # 5. Aggregate by Ingredient + Date
        agg_df = merged.groupby(["forecast_date", "ingredient", "unit"])["ingredient_qty"].sum().reset_index()
        
        return agg_df.to_dict(orient="records")

    def generate_ingredient_restock_plan(self):
        # 1. Get Ingredient Forecast
        ing_forecast_list = self.predict_ingredients_next_7_days()
        if not ing_forecast_list:
            return []
            
        ing_df = pd.DataFrame(ing_forecast_list)
        
        # 2. Get Stock Master
        stock_file = os.path.join(os.path.dirname(self.demand_file), "kitchen_item_stock_sheet.xlsx")
        if not os.path.exists(stock_file):
            return []
            
        stock_df = self._read_dataset(stock_file)
        
        # Normalize column names
        stock_df.columns = [c.strip().lower().replace(' ', '_') for c in stock_df.columns]
        
        # 3. Join Stock Info to Forecast
        # kitchen_item_stock_sheet.xlsx has 'item_name', map to 'ingredient'
        stock_dict = stock_df.set_index("item_name").to_dict(orient="index")

        plan = []
        # The ing_forecast_list contains daily forecasts for each ingredient
        # We need to aggregate the forecast for the entire period (e.g., 7 days)
        # and then compare with current stock.
        
        # Aggregate ingredient forecast by ingredient and unit for the entire forecast period
        # This assumes we want to check total usage over the forecast period against current stock
        # If daily reorder is needed, the logic would be different.
        
        # For this plan, let's assume we want to know total usage over the next 7 days
        # and compare it to current stock, considering shelf life.
        
        # First, sum up the predicted usage for each ingredient over the entire forecast period
        # (or within shelf life, as per original logic)
        
        # The original logic was more sophisticated, considering shelf life.
        # The provided edit seems to simplify it to a daily check or a different aggregation.
        # Let's try to adapt the original logic with the new stock file structure and column names.
        
        # stock_df: item_name, unit, shelf_life_days, current_stock_qty
        
        results = []
        
        unique_ingredients_in_stock = stock_df["item_name"].unique() # Use item_name from stock_df
        
        for ing in unique_ingredients_in_stock:
            # Filter stock info using 'item_name'
            stock_info = stock_dict.get(ing, {})
            current_stock = stock_info.get("current_stock_qty", 0)
            
            # Default shelf life if not in file
            shelf_life = stock_info.get("shelf_life_days", 7)
            
            # Filter forecast for this ingredient (which is 'ingredient' in ing_df)
            ing_forecast = ing_df[ing_df["ingredient"] == ing].sort_values("forecast_date")
            
            if ing_forecast.empty:
                continue
                
            # Use unit from forecast (row) instead of stock file
            unit = ing_forecast["unit"].iloc[0]
                
            # SHELF LIFE LOGIC (retained from original)
            # We only CARE about usage within the shelf life window.
            # E.g. if shelf_life is 2 days, we only care if we run out in next 2 days.
            # But usually reorder logic is: Do we have enough stock to cover X period?
            # PRD: stock_days = min(7, shelf_life_days)
            # reorder_needed if predicted_usage(stock_days) > current_stock
            
            days_to_check = min(7, int(shelf_life))
            
            # Sum usage for those days
            relevant_usage = ing_forecast.head(days_to_check)["ingredient_qty"].sum()
            
            reorder_needed = relevant_usage > current_stock
            shortage = max(0, relevant_usage - current_stock)
            
            suggested_reorder = shortage
            
            results.append({
                "ingredient": ing,
                "unit": unit,
                "current_stock": float(current_stock),
                "shelf_life_days": int(shelf_life),
                "days_checked": days_to_check,
                "predicted_usage_in_period": float(relevant_usage),
                "reorder_needed": bool(reorder_needed),
                "suggested_reorder_qty": float(suggested_reorder)
            })
            
        return results

    def get_eda_stats(self):
        try:
           df = self._read_dataset(self.sales_file)
        except Exception as e:
           print(f"Error loading sales data: {e}")
           return {"error": "Sales data not found"}
           
        df.columns = [c.strip().lower().replace(' ', '_') for c in df.columns]
        
        total_revenue = float(df['total_price'].sum())
        top_categories = df.groupby('item_category')['total_price'].sum().sort_values(ascending=False).head(5).to_dict()
        
        # Convert int64 to int for JSON serialization
        top_categories = {k: float(v) for k, v in top_categories.items()}
        
        return {
            "total_revenue": total_revenue,
            "top_categories_revenue": top_categories,
            "total_transactions": len(df)
        }
