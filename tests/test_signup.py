"""
Tests for the POST /activities/{activity_name}/signup endpoint.
Uses Arrange-Act-Assert (AAA) pattern for clarity.
"""
import pytest


def test_signup_student_successfully(client):
    """
    Test that a student can successfully sign up for an activity.
    
    ARRANGE: Prepare activity name and email
    ACT: Make a POST request to signup endpoint
    ASSERT: Verify status 200 and confirmation message
    """
    # ARRANGE
    activity_name = "Basketball"
    email = "student@test.com"
    
    # ACT
    response = client.post(
        f"/activities/{activity_name}/signup?email={email}"
    )
    
    # ASSERT
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    data = response.json()
    assert "message" in data
    assert email in data["message"]
    assert activity_name in data["message"]


def test_signup_adds_participant_to_activity(client):
    """
    Test that after signup, the participant is added to the activity's participant list.
    
    ARRANGE: Get initial activity data, select activity and email
    ACT: Sign up a student
    ASSERT: Verify participant is in updated activity list
    """
    # ARRANGE
    activity_name = "Soccer"
    email = "new_student@test.com"
    
    # Get initial participants count
    initial_response = client.get("/activities")
    initial_participants = initial_response.json()[activity_name]["participants"].copy()
    
    # ACT
    signup_response = client.post(
        f"/activities/{activity_name}/signup?email={email}"
    )
    
    # ASSERT - Signup successful
    assert signup_response.status_code == 200
    
    # Get updated activities
    updated_response = client.get("/activities")
    updated_participants = updated_response.json()[activity_name]["participants"]
    
    # Verify participant was added
    assert email in updated_participants
    assert len(updated_participants) == len(initial_participants) + 1


def test_signup_to_nonexistent_activity(client):
    """
    Test that signing up to a non-existent activity returns 404.
    
    ARRANGE: Prepare invalid activity name
    ACT: Try to sign up to non-existent activity
    ASSERT: Verify 404 status and error message
    """
    # ARRANGE
    activity_name = "Nonexistent Activity"
    email = "student@test.com"
    
    # ACT
    response = client.post(
        f"/activities/{activity_name}/signup?email={email}"
    )
    
    # ASSERT
    assert response.status_code == 404, f"Expected 404, got {response.status_code}"
    data = response.json()
    assert "detail" in data
    assert "not found" in data["detail"].lower()


def test_signup_duplicate_student(client):
    """
    Test that a student cannot sign up twice for the same activity.
    
    ARRANGE: Student is already in activity participants
    ACT: Try to sign up for the same activity again
    ASSERT: Verify 400 status and "already signed up" message
    """
    # ARRANGE
    activity_name = "Chess Club"
    # Chess Club already has: ["michael@mergington.edu", "daniel@mergington.edu"]
    email = "michael@mergington.edu"
    
    # ACT
    response = client.post(
        f"/activities/{activity_name}/signup?email={email}"
    )
    
    # ASSERT
    assert response.status_code == 400, f"Expected 400, got {response.status_code}"
    data = response.json()
    assert "detail" in data
    assert "already" in data["detail"].lower()


def test_signup_updates_availability(client):
    """
    Test that signing up reduces available spots.
    
    ARRANGE: Get initial availability for an activity
    ACT: Sign up a new student
    ASSERT: Verify spots available decreased by 1
    """
    # ARRANGE
    activity_name = "Art Studio"
    email = "test_artist@test.com"
    
    initial_response = client.get("/activities")
    initial_max = initial_response.json()[activity_name]["max_participants"]
    initial_participants = len(initial_response.json()[activity_name]["participants"])
    initial_spots = initial_max - initial_participants
    
    # ACT
    client.post(
        f"/activities/{activity_name}/signup?email={email}"
    )
    
    # ASSERT
    updated_response = client.get("/activities")
    updated_participants = len(updated_response.json()[activity_name]["participants"])
    updated_spots = initial_max - updated_participants
    
    assert updated_spots == initial_spots - 1, "Available spots should decrease by 1"
