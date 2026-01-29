import urllib.request
import json
import urllib.error

url = "http://127.0.0.1:8000/inventory/update"
# Minimal valid payload matching StockUpdateItem schema
data = [
    {
        "ingredient": "Rice", 
        "unit": "g", 
        "shelf_life_days": 180, 
        "current_stock_qty": 5000.0, 
        "reorder_point_days": 7, 
        "max_stock_days": 7
    }
]

print(f"Sending POST to {url}...")
try:
    req = urllib.request.Request(
        url, 
        data=json.dumps(data).encode('utf-8'), 
        headers={'Content-Type': 'application/json'}
    )
    with urllib.request.urlopen(req) as response:
        print("Success:", response.read().decode('utf-8'))
except urllib.error.HTTPError as e:
    print(f"HTTP Error {e.code}: {e.reason}")
    body = e.read().decode('utf-8')
    print("Response Body:", body)
except Exception as e:
    print(f"Connection Error: {e}")
