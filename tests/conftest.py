"""
Pytest configuration and shared fixtures for FastAPI tests.
"""
import copy
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# Add src directory to path so we can import app
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from app import app, activities


@pytest.fixture
def sample_activities():
    """
    Provide a fresh copy of activities data for each test.
    This ensures test isolation and prevents data pollution between tests.
    """
    return copy.deepcopy(activities)


@pytest.fixture
def client(sample_activities, monkeypatch):
    """
    Create a TestClient with fresh, isolated activities data.
    
    ARRANGE: Set up the test client with clean data
    """
    # Monkeypatch the app's activities module to use our fresh copy
    import app as app_module
    monkeypatch.setattr(app_module, "activities", sample_activities)
    
    return TestClient(app)
