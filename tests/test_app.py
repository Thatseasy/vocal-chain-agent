import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock, patch

# Need to set ENV vars or mock them before importing app if app loads config on import
# But config_manager handles missing file gracefully.

from src.app import app

client = TestClient(app)

@pytest.fixture
def mock_engine():
    with patch("src.app.engine") as mock:
        mock.running = False
        mock.plugins = []
        mock.notion = None
        mock.gemini = None
        mock.initialize.return_value = True
        yield mock

def test_get_status(mock_engine):
    response = client.get("/api/status")
    assert response.status_code == 200
    data = response.json()
    assert "running" in data
    assert "plugins_loaded" in data

def test_get_config():
    response = client.get("/api/config")
    assert response.status_code == 200
    # Returns default config if empty
    assert "gemini_api_key" in response.json()

def test_update_config():
    payload = {"gemini_api_key": "TEST_KEY"}
    response = client.post("/api/config", json=payload)
    assert response.status_code == 200
    
    # Verify it updated
    response = client.get("/api/config")
    assert response.json()["gemini_api_key"] == "TEST_KEY"

def test_start_engine(mock_engine):
    mock_engine.running = False
    
    # We need to mock threading.Thread to avoid actally spawning threads
    with patch("threading.Thread") as mock_thread:
        response = client.post("/api/start")
        assert response.status_code == 200
        mock_engine.initialize.assert_called_once()
        mock_thread.return_value.start.assert_called_once()
        
def test_start_engine_already_running(mock_engine):
    mock_engine.running = True
    response = client.post("/api/start")
    assert response.status_code == 200
    assert response.json()["message"] == "Engine already running"

def test_stop_engine(mock_engine):
    response = client.post("/api/stop")
    assert response.status_code == 200
    mock_engine.stop.assert_called_once()

def test_static_files():
    # Static files are mounted at root "/"
    response = client.get("/index.html")
    assert response.status_code == 200
    assert "<title>Vocal Chain Agent - Dashboard</title>" in response.text

    response = client.get("/setup.html")
    assert response.status_code == 200
    assert "<title>Vocal Chain Agent - Setup</title>" in response.text
