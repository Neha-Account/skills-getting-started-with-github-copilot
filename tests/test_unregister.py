"""
Tests for the POST /activities/{activity_name}/unregister endpoint.
Uses Arrange-Act-Assert (AAA) pattern for clarity.
"""
import pytest


def test_unregister_student_successfully(client):
    """
    Test that a student can successfully unregister from an activity.
    
    ARRANGE: Select an activity with participants
    ACT: Make a POST request to unregister endpoint
    ASSERT: Verify status 200 and confirmation message
    """
    # ARRANGE
    activity_name = "Chess Club"
    # Chess Club has participants: ["michael@mergington.edu", "daniel@mergington.edu"]
    email = "michael@mergington.edu"
    
    # ACT
    response = client.post(
        f"/activities/{activity_name}/unregister?email={email}"
    )
    
    # ASSERT
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    data = response.json()
    assert "message" in data
    assert email in data["message"]
    assert activity_name in data["message"]


def test_unregister_removes_participant_from_activity(client):
    """
    Test that after unregister, the participant is removed from the activity's list.
    
    ARRANGE: Get initial activity data with participants
    ACT: Unregister a student
    ASSERT: Verify participant no longer in activity list
    """
    # ARRANGE
    activity_name = "Programming Class"
    # Programming Class has participants: ["emma@mergington.edu", "sophia@mergington.edu"]
    email = "emma@mergington.edu"
    
    initial_response = client.get("/activities")
    initial_participants = initial_response.json()[activity_name]["participants"].copy()
    assert email in initial_participants, "Setup: Email should be in initial participants"
    
    # ACT
    unregister_response = client.post(
        f"/activities/{activity_name}/unregister?email={email}"
    )
    
    # ASSERT - Unregister successful
    assert unregister_response.status_code == 200
    
    # Get updated activities
    updated_response = client.get("/activities")
    updated_participants = updated_response.json()[activity_name]["participants"]
    
    # Verify participant was removed
    assert email not in updated_participants
    assert len(updated_participants) == len(initial_participants) - 1


def test_unregister_from_nonexistent_activity(client):
    """
    Test that unregistering from a non-existent activity returns 404.
    
    ARRANGE: Prepare invalid activity name
    ACT: Try to unregister from non-existent activity
    ASSERT: Verify 404 status and error message
    """
    # ARRANGE
    activity_name = "Nonexistent Activity"
    email = "student@test.com"
    
    # ACT
    response = client.post(
        f"/activities/{activity_name}/unregister?email={email}"
    )
    
    # ASSERT
    assert response.status_code == 404, f"Expected 404, got {response.status_code}"
    data = response.json()
    assert "detail" in data
    assert "not found" in data["detail"].lower()


def test_unregister_student_not_enrolled(client):
    """
    Test that unregistering a student not in the activity returns 400.
    
    ARRANGE: Select activity and email that is NOT in participants
    ACT: Try to unregister non-enrolled student
    ASSERT: Verify 400 status and error message
    """
    # ARRANGE
    activity_name = "Debate Team"
    # Debate Team has no participants initially
    email = "not_enrolled@test.com"
    
    # ACT
    response = client.post(
        f"/activities/{activity_name}/unregister?email={email}"
    )
    
    # ASSERT
    assert response.status_code == 400, f"Expected 400, got {response.status_code}"
    data = response.json()
    assert "detail" in data
    assert "not" in data["detail"].lower() or "registered" in data["detail"].lower()


def test_unregister_updates_availability(client):
    """
    Test that unregistering increases available spots.
    
    ARRANGE: Get initial availability, select activity with participants
    ACT: Unregister a student
    ASSERT: Verify spots available increased by 1
    """
    # ARRANGE
    activity_name = "Gym Class"
    # Gym Class has participants: ["john@mergington.edu", "olivia@mergington.edu"]
    email = "john@mergington.edu"
    
    initial_response = client.get("/activities")
    initial_max = initial_response.json()[activity_name]["max_participants"]
    initial_participants = len(initial_response.json()[activity_name]["participants"])
    initial_spots = initial_max - initial_participants
    
    # ACT
    client.post(
        f"/activities/{activity_name}/unregister?email={email}"
    )
    
    # ASSERT
    updated_response = client.get("/activities")
    updated_participants = len(updated_response.json()[activity_name]["participants"])
    updated_spots = initial_max - updated_participants
    
    assert updated_spots == initial_spots + 1, "Available spots should increase by 1"


def test_unregister_then_signup_again(client):
    """
    Test that a student can unregister and then sign up again for the same activity.
    
    ARRANGE: Get student already in activity
    ACT: Unregister, then immediately sign up again
    ASSERT: Verify both operations succeed and student ends in activity
    """
    # ARRANGE
    activity_name = "Chess Club"
    email = "daniel@mergington.edu"  # In Chess Club initially
    
    # ACT - Unregister
    unregister_response = client.post(
        f"/activities/{activity_name}/unregister?email={email}"
    )
    
    # ASSERT - Unregister successful
    assert unregister_response.status_code == 200
    
    # ACT - Sign up again
    signup_response = client.post(
        f"/activities/{activity_name}/signup?email={email}"
    )
    
    # ASSERT - Signup successful
    assert signup_response.status_code == 200
    
    # Verify student is back in activity
    final_response = client.get("/activities")
    final_participants = final_response.json()[activity_name]["participants"]
    assert email in final_participants
