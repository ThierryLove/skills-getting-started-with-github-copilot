import pytest


class TestSignup:
    """Test suite for POST /activities/{activity_name}/signup endpoint."""

    def test_signup_success(self, client, reset_activities):
        """
        Arrange: New email and valid activity name
        Act: POST signup request
        Assert: Student is added to activity and response is 200
        """
        # Arrange
        activity_name = "Chess Club"
        email = "newtestuser@mergington.edu"

        # Act
        response = client.post(
            f"/activities/{activity_name}/signup?email={email}"
        )

        # Assert
        assert response.status_code == 200
        assert "Signed up" in response.json()["message"]
        
        # Verify participant was added
        activities_response = client.get("/activities")
        activity = activities_response.json()[activity_name]
        assert email in activity["participants"]

    def test_signup_nonexistent_activity(self, client, reset_activities):
        """
        Arrange: Activity does not exist
        Act: POST signup request to nonexistent activity
        Assert: Response is 404 with appropriate error
        """
        # Arrange
        activity_name = "Nonexistent Activity"
        email = "test@mergington.edu"

        # Act
        response = client.post(
            f"/activities/{activity_name}/signup?email={email}"
        )

        # Assert
        assert response.status_code == 404
        assert "Activity not found" in response.json()["detail"]

    def test_signup_already_registered(self, client, reset_activities):
        """
        Arrange: Email is already registered for activity
        Act: POST signup request with duplicate email
        Assert: Response is 400 with duplicate error
        """
        # Arrange
        activity_name = "Chess Club"
        email = "michael@mergington.edu"  # Already registered in Chess Club

        # Act
        response = client.post(
            f"/activities/{activity_name}/signup?email={email}"
        )

        # Assert
        assert response.status_code == 400
        assert "already signed up" in response.json()["detail"]

    def test_signup_activity_full(self, client, reset_activities):
        """
        Arrange: Activity is at max capacity
        Act: POST signup request to full activity
        Assert: Response is 400 with full activity error
        """
        # Arrange
        # Find a small activity to fill up quickly
        # Basketball has max 15 and 1 participant, let's use a smaller one
        activity_name = "Debate Team"
        email_base = "student"
        
        # Get current participants
        response = client.get("/activities")
        activity = response.json()[activity_name]
        max_participants = activity["max_participants"]
        current_count = len(activity["participants"])
        
        # Fill up the activity
        for i in range(current_count, max_participants):
            new_email = f"{email_base}{i}@mergington.edu"
            client.post(f"/activities/{activity_name}/signup?email={new_email}")
        
        # Try to signup when full
        new_email = f"{email_base}overflow@mergington.edu"

        # Act
        response = client.post(
            f"/activities/{activity_name}/signup?email={new_email}"
        )

        # Assert
        assert response.status_code == 400
        assert "full" in response.json()["detail"].lower()

    def test_signup_with_special_characters_in_email(self, client, reset_activities):
        """
        Arrange: Email contains special characters that need URL encoding
        Act: POST signup with URL-encoded email
        Assert: Request succeeds and participant is added correctly
        """
        # Arrange
        activity_name = "Chess Club"
        email = "test+tag@mergington.edu"

        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )

        # Assert
        assert response.status_code == 200
        
        # Verify participant was added with correct email
        activities_response = client.get("/activities")
        activity = activities_response.json()[activity_name]
        assert email in activity["participants"]

    def test_signup_multiple_different_activities(self, client, reset_activities):
        """
        Arrange: Same student signs up for multiple activities
        Act: POST signup for two different activities
        Assert: Student is registered for both activities
        """
        # Arrange
        email = "multiactivity@mergington.edu"
        activity1 = "Chess Club"
        activity2 = "Programming Class"

        # Act
        response1 = client.post(f"/activities/{activity1}/signup?email={email}")
        response2 = client.post(f"/activities/{activity2}/signup?email={email}")

        # Assert
        assert response1.status_code == 200
        assert response2.status_code == 200
        
        activities_response = client.get("/activities")
        activities = activities_response.json()
        assert email in activities[activity1]["participants"]
        assert email in activities[activity2]["participants"]
