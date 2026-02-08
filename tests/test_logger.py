import pytest
from src.logger import Logger

def test_logger_callback():
    logger = Logger()
    logs = []
    
    def callback(level, msg):
        logs.append((level, msg))
        
    logger.add_callback(callback)
    
    logger.info("TEST", "Hello World")
    
    assert len(logs) == 1
    assert logs[0][0] == "INFO"
    assert "Hello World" in logs[0][1]
    assert "[TEST]" in logs[0][1]

def test_logger_levels():
    logger = Logger()
    # Just verifying methods exist and run without error
    logger.warning("TEST", "Warning msg")
    logger.error("TEST", "Error msg")
    logger.success("TEST", "Success msg")
