import asyncio
from fastapi import FastAPI, HTTPException, WebSocket
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import json

from src.engine import engine
from src.config_manager import config_manager, AppConfig
from src.logger import logger

app = FastAPI(title="Vocal Chain Agent")

# CORS (Allow local frontend dev if needed, though we serve static)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Models
class ConfigUpdate(BaseModel):
    gemini_api_key: Optional[str] = None
    notion_token: Optional[str] = None
    requests_db_id: Optional[str] = None
    chains_db_id: Optional[str] = None
    plugin_db_id: Optional[str] = None

# --- API Endpoints ---

@app.get("/api/status")
async def get_status():
    return {
        "running": engine.running,
        "plugins_loaded": len(engine.plugins),
        "notion_connected": engine.notion is not None and engine.notion.client is not None,
        "gemini_connected": engine.gemini is not None and engine.gemini.client is not None
    }

@app.post("/api/start")
async def start_engine():
    if engine.running:
        return {"message": "Engine already running"}
    
    # Run initialize first just in case config changed
    if not engine.initialize():
        raise HTTPException(status_code=400, detail="Failed to initialize engine. Check logs/config.")
    
    # Start the loop in a background task
    import threading
    thread = threading.Thread(target=engine.process_loop, daemon=True)
    thread.start()
    
    return {"message": "Engine started"}

@app.post("/api/stop")
async def stop_engine():
    engine.stop()
    return {"message": "Engine stopping..."}

@app.post("/api/scan")
async def scan_plugins():
    if engine.running:
        raise HTTPException(status_code=400, detail="Cannot scan while engine is running. Stop it first.")
    
    # Run scan in background to not block API
    import threading
    thread = threading.Thread(target=engine.scan_plugins, daemon=True)
    thread.start()
    
    return {"message": "Scan started check logs."}

@app.get("/api/config")
async def get_config():
    return config_manager.config

@app.post("/api/config")
async def update_config(config: ConfigUpdate):
    # Update only provided fields
    data = config.model_dump(exclude_unset=True)
    for key, value in data.items():
        config_manager.set(key, value)
    return {"message": "Config updated"}

# --- WebSocket for Logs ---
@app.websocket("/ws/logs")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    
    async def send_log(level: str, message: str):
        try:
            await websocket.send_json({"level": level, "message": message})
        except Exception:
            pass

    loop = asyncio.get_running_loop()
    
    def log_callback(level, message):
        # Schedule the send on the main loop
        asyncio.run_coroutine_threadsafe(send_log(level, message), loop)
        
    logger.add_callback(log_callback)
    
    try:
        while True:
            await websocket.receive_text() # Keep connection open
    except Exception:
        pass
    finally:
        # cleanup
        if log_callback in logger.callbacks:
            logger.callbacks.remove(log_callback)


# Serve Static Files (Frontend)
import os
import sys

# PyInstaller compatibility: helper to find resource paths
def resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.dirname(__file__), "..", relative_path)

static_dir = resource_path("static")

if not os.path.exists(static_dir):
    # Fallback or create if missing (though inside exe it won't be creatable)
    if not hasattr(sys, '_MEIPASS'):
        os.makedirs(static_dir)

app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
