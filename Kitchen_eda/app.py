from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import os
import shutil
import pandas as pd
from prediction_engine import PredictionEngine

app = FastAPI(title="Restaurant Analytics API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Engine
# Ensure data files are in current directory or specify path
current_dir = os.path.dirname(os.path.abspath(__file__))
engine = PredictionEngine(data_dir=current_dir)

class StockItem(BaseModel):
    item_name: str
    current_stock: int

class ReorderRequest(BaseModel):
    stock: List[StockItem]

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/train")
def train_model():
    try:
        scores = engine.train_models()
        return {"status": "success", "mae_scores": scores}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/forecast")
def get_forecast():
    try:
        forecast = engine.predict_next_7_days()
        return {"forecast": forecast}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/reorder-suggestions")
def get_reorder_suggestions(request: ReorderRequest):
    try:
        stock_data = [item.dict() for item in request.stock]
        suggestions = engine.generate_reorder_suggestions(stock_data)
        return {"suggestions": suggestions}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/ingredients/forecast")
def get_ingredient_forecast():
    try:
        forecast = engine.predict_ingredients_next_7_days()
        return {"forecast": forecast}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/ingredients/restock")
def get_ingredient_restock():
    try:
        # Uses internal CSV stock master
        plan = engine.generate_ingredient_restock_plan()
        return {"plan": plan}
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/mapping")
def get_mapping():
    try:
        # Explicitly look in dataset folder
        mapping_file = os.path.join(current_dir, "dataset", "recipe_mapping_generated.csv")
        
        if not os.path.exists(mapping_file):
            print(f"❌ Mapping file not found at: {mapping_file}")
            return {"mapping": []}
            
        df = engine._read_dataset(mapping_file)
        return {"mapping": df.to_dict(orient="records")}
    except Exception as e:
         print(f"❌ Error loading mapping: {e}")
         raise HTTPException(status_code=500, detail=str(e))

@app.post("/upload")
async def upload_file(file: UploadFile = File(...), type: str = "sales"):
    try:
        dataset_dir = os.path.join(current_dir, "dataset")
        os.makedirs(dataset_dir, exist_ok=True)
        
        # Determine filename based on type
        if type == "sales":
            filename = "sales_data.csv" # Updated from original messy name
        elif type == "mapping":
            filename = "recipe_mapping_generated.csv"
        elif type == "stock":
            filename = "ingredient_stock_master.csv"
        else:
            filename = file.filename # Fallback
            
        file_path = os.path.join(dataset_dir, filename)
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        return {"status": "success", "filename": filename, "message": f"Successfully uploaded {type} dataset"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

class StockUpdateItem(BaseModel):
    ingredient: str
    unit: str
    shelf_life_days: int
    current_stock_qty: float
    reorder_point_days: int
    max_stock_days: int

@app.post("/inventory/update")
def update_inventory(items: List[StockUpdateItem]):
    try:
        data = [item.dict() for item in items]
        engine.save_stock_master(data)
        return {"status": "success", "message": "Inventory updated"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

class MappingUpdateItem(BaseModel):
    item_name: str
    ingredient: str
    qty_per_plate: float
    unit: str

@app.post("/mapping/update")
def update_mapping(items: List[MappingUpdateItem]):
    try:
        data = [item.dict() for item in items]
        engine.save_recipe_mapping(data)
        return {"status": "success", "message": "Recipes updated"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/eda/stats")
def get_eda_stats():
    try:
        stats = engine.get_eda_stats()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Mount Static Files (React Build)
client_dist = os.path.join(os.path.dirname(os.path.abspath(__file__)), "client", "dist")
if os.path.exists(client_dist):
    print(f"✅ Frontend found at {client_dist}. Mounting...")
    app.mount("/assets", StaticFiles(directory=os.path.join(client_dist, "assets")), name="assets")
    
    @app.get("/{full_path:path}")
    async def serve_react_app(full_path: str):
        # API routes are handled above. If execution reaches here, check if file exists, else serve index.html
        file_path = os.path.join(client_dist, full_path)
        if os.path.exists(file_path) and os.path.isfile(file_path):
             return FileResponse(file_path)
        return FileResponse(os.path.join(client_dist, "index.html"))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
