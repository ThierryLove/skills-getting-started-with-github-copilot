import pytest
import copy
from fastapi.testclient import TestClient
from src.app import app, activities


@pytest.fixture
def client():
    """Provide a TestClient instance for making requests to the app."""
    return TestClient(app)


@pytest.fixture
def reset_activities():
    """Reset activities to initial state before each test."""
    # Store original activities
    original_activities = copy.deepcopy(activities)
    
    # Yield to the test
    yield
    
    # Restore activities after test
    activities.clear()
    activities.update(copy.deepcopy(original_activities))
