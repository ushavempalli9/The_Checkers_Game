import pytest
import sys
from pathlib import Path

# Add the parent directory to Python path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import fixtures from utilities
from utilities.conftest import browser_options, test_config, test_data

# Re-export the fixtures so they're available to tests
__all__ = ['browser_options', 'test_config', 'test_data']
