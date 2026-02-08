import uvicorn
import webbrowser
import threading
import time
import os
import sys
from src.app import app
from src.config_manager import config_manager

def open_browser():
    # Wait a bit for server to start
    time.sleep(1.5)
    
    # Check if configured
    if not config_manager.gemini_api_key or not config_manager.notion_token:
        url = "http://localhost:8000/setup.html"
    else:
        url = "http://localhost:8000/index.html"
        
    print(f"Opening browser at {url}")
    webbrowser.open(url)

def main():
    # Start browser in a separate thread
    threading.Thread(target=open_browser, daemon=True).start()
    
    # Run Uvicorn
    # If frozen (PyInstaller), we might need to handle multiprocessing if using workers, 
    # but for 1 worker it's fine.
    print("Starting Vocal Chain Agent Server...")
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")

if __name__ == "__main__":
    # PyInstaller multiprocessing fix for Windows
    # (Though we are not using uvicorn workers > 1, good practice)
    from multiprocessing import freeze_support
    freeze_support()
    
    main()
