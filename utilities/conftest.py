import pytest
import os
import sys
from pathlib import Path

# Add the current directory to Python path for imports
sys.path.insert(0, str(Path(__file__).parent))

# Pytest configuration
def pytest_configure(config):
    """Configure pytest with custom markers and options"""
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )
    config.addinivalue_line(
        "markers", "ui: marks tests as UI tests requiring browser interaction"
    )

def pytest_collection_modifyitems(config, items):
    """Automatically mark tests based on their names"""
    for item in items:
        if "test_01" in item.name or "test_02" in item.name:
            item.add_marker(pytest.mark.integration)
        elif "test_03" in item.name or "test_04" in item.name or "test_05" in item.name:
            item.add_marker(pytest.mark.ui)
        elif "test_06" in item.name or "test_07" in item.name:
            item.add_marker(pytest.mark.ui)
        elif "test_08" in item.name:
            item.add_marker(pytest.mark.integration)
            item.add_marker(pytest.mark.slow)

# Environment variables and configuration
@pytest.fixture(scope="session")
def test_config():
    """Provide test configuration"""
    return {
        "base_url": "https://www.gamesforthebrain.com/game/checkers/",
        "timeout": 10,
        "implicit_wait": 10,
        "headless": os.getenv("HEADLESS", "false").lower() == "true"
    }

# Browser options configuration
@pytest.fixture(scope="session")
def browser_options(test_config):
    """Provide browser options for Selenium"""
    from selenium.webdriver.chrome.options import Options
    
    options = Options()
    
    if test_config["headless"]:
        options.add_argument("--headless=new")
    
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--disable-extensions")
    options.add_argument("--disable-plugins")

    
    return options

# Test data
@pytest.fixture(scope="session")
def test_data():
    """Provide test data for the checkers game"""
    return {
        "expected_orange_pieces": 12,
        "expected_blue_pieces": 12,
        "max_moves": 5,
        "restart_timeout": 5
    }
