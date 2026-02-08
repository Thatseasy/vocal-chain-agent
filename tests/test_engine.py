import pytest
from unittest.mock import MagicMock, patch
from src.engine import Engine

@pytest.fixture
def mock_integrations():
    with patch("src.engine.NotionIntegrator") as mock_notion, \
         patch("src.engine.GeminiIntegrator") as mock_gemini:
        
        # Setup mock instances
        notion_instance = mock_notion.return_value
        notion_instance.client = MagicMock() # Simulate successful init
        
        gemini_instance = mock_gemini.return_value
        gemini_instance.client = MagicMock() # Simulate successful init
        
        yield mock_notion, mock_gemini

def test_engine_initialization_success(mock_integrations):
    engine = Engine()
    
    # Mock loading plugins to avoid file I/O
    with patch.object(engine, "_load_plugins_cache", return_value=[{"name": "TestPlugin"}]):
        success = engine.initialize()
        
    assert success is True
    assert engine.plugins == [{"name": "TestPlugin"}]
    assert engine.notion is not None
    assert engine.gemini is not None

def test_engine_initialization_failure(mock_integrations):
    engine = Engine()
    
    # Simulate Notion failure
    mock_notion_cls, _ = mock_integrations
    mock_notion_cls.return_value.client = None
    
    with patch.object(engine, "_load_plugins_cache", return_value=[]):
        success = engine.initialize()
        
    assert success is False

@patch("subprocess.run")
def test_scan_plugins(mock_subprocess):
    engine = Engine()
    
    # Mock success
    mock_subprocess.return_value.returncode = 0
    
    with patch.object(engine, "_load_plugins_cache", return_value=[{"name": "NewPlugin"}]):
        engine.scan_plugins()
        
    assert engine.plugins == [{"name": "NewPlugin"}]
    mock_subprocess.assert_called_once()
