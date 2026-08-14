"""
Tests for the GET /activities endpoint.
Uses Arrange-Act-Assert (AAA) pattern for clarity.
"""
import pytest


def test_get_activities_returns_all_activities(client):
    """
    Test that GET /activities returns all activities.
    
    ARRANGE: Client is ready with sample data
    ACT: Make a GET request to /activities
    ASSERT: Verify status 200 and response contains all 9 activities
    """
    # ARRANGE
    # (client fixture already set up with fresh data)
    
    # ACT
    response = client.get("/activities")
    
    # ASSERT
    assert response.status_code == 200, "Should return 200 OK"
    activities = response.json()
    assert len(activities) == 9, f"Should return 9 activities, got {len(activities)}"
    
    # Verify specific activities are present
    activity_names = list(activities.keys())
    assert "Chess Club" in activity_names
    assert "Programming Class" in activity_names
    assert "Basketball" in activity_names


def test_get_activities_response_structure(client):
    """
    Test that each activity has the correct response structure.
    
    ARRANGE: Client is ready with sample data
    ACT: Make a GET request to /activities
    ASSERT: Verify each activity has required fields
    """
    # ARRANGE
    # (client fixture already set up)
    
    # ACT
    response = client.get("/activities")
    activities = response.json()
    
    # ASSERT
    assert response.status_code == 200
    
    for activity_name, activity_data in activities.items():
        assert "description" in activity_data, f"{activity_name} missing 'description'"
        assert "schedule" in activity_data, f"{activity_name} missing 'schedule'"
        assert "max_participants" in activity_data, f"{activity_name} missing 'max_participants'"
        assert "participants" in activity_data, f"{activity_name} missing 'participants'"
        
        # Verify data types
        assert isinstance(activity_data["description"], str)
        assert isinstance(activity_data["schedule"], str)
        assert isinstance(activity_data["max_participants"], int)
        assert isinstance(activity_data["participants"], list)
