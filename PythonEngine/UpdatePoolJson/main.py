# main.py (Python Backend)
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from PythonEngine.UpdatePoolJson.PoolControl import PoolController
import json
import os

app = FastAPI()

# Allow Next.js (localhost:3000) to talk to this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

controller = PoolController()


@app.get("/api/status")
def get_status():
    """Returns the latest pool counts and bot status."""
    # You can read the JSON files saved by PoolControl here
    data = {}
    for dex in ["raydium", "meteora", "orca"]:
        try:
            with open(f"data/{dex}_pools.json", "r") as f:
                content = json.load(f)
                data[dex] = content.get("pool_count", 0)
        except FileNotFoundError:
            data[dex] = 0

    # In the future, you can add "is_running": True/False here
    return {"status": "active", "pools": data}


@app.post("/api/trigger-update")
def trigger_update():
    """Force an immediate update instead of waiting for the hour."""
    controller.update_all_jsons()
    return {"message": "Update triggered"}
