import pytest


class TestUnsignup:
    """Test suite for DELETE /activities/{activity_name}/signup endpoint."""

    def test_unsignup_success(self, client, reset_activities):
        """
        Arrange: Student is registered for an activity
        Act: DELETE signup request to remove student
        Assert: Student is removed and response is 200
        """
        # Arrange
        activity_name = "Chess Club"
        email = "michael@mergington.edu"  # Already registered

        # Act
        response = client.delete(
            f"/activities/{activity_name}/signup?email={email}"
        )

        # Assert
        assert response.status_code == 200
        assert "Unregistered" in response.json()["message"]
        
        # Verify participant was removed
        activities_response = client.get("/activities")
        activity = activities_response.json()[activity_name]
        assert email not in activity["participants"]

    def test_unsignup_nonexistent_activity(self, client, reset_activities):
        """
        Arrange: Activity does not exist
        Act: DELETE signup request to nonexistent activity
        Assert: Response is 404 with appropriate error
        """
        # Arrange
        activity_name = "Nonexistent Activity"
        email = "test@mergington.edu"

        # Act
        response = client.delete(
            f"/activities/{activity_name}/signup?email={email}"
        )

        # Assert
        assert response.status_code == 404
        assert "Activity not found" in response.json()["detail"]

    def test_unsignup_not_registered(self, client, reset_activities):
        """
        Arrange: Email is not registered for the activity
        Act: DELETE signup request for unregistered email
        Assert: Response is 400 with not registered error
        """
        # Arrange
        activity_name = "Chess Club"
        email = "notregistered@mergington.edu"

        # Act
        response = client.delete(
            f"/activities/{activity_name}/signup?email={email}"
        )

        # Assert
        assert response.status_code == 400
        assert "not signed up" in response.json()["detail"]

    def test_unsignup_then_can_signup_again(self, client, reset_activities):
        """
        Arrange: Student is registered and then unregisters
        Act: DELETE signup, then POST signup again
        Assert: Student can register again successfully
        """
        # Arrange
        activity_name = "Chess Club"
        email = "reregister@mergington.edu"

        # First signup
        client.post(f"/activities/{activity_name}/signup?email={email}")

        # Act - Unsignup
        unsignup_response = client.delete(
            f"/activities/{activity_name}/signup?email={email}"
        )
        
        # Act - Re-signup
        resignup_response = client.post(
            f"/activities/{activity_name}/signup?email={email}"
        )

        # Assert
        assert unsignup_response.status_code == 200
        assert resignup_response.status_code == 200
        
        activities_response = client.get("/activities")
        activity = activities_response.json()[activity_name]
        assert email in activity["participants"]

    def test_unsignup_frees_spot_for_others(self, client, reset_activities):
        """
        Arrange: Activity is full, then someone unregisters
        Act: DELETE signup from one student, then POST signup for new student
        Assert: New student can now register in freed spot
        """
        # Arrange
        activity_name = "Debate Team"
        
        # Get activity details
        response = client.get("/activities")
        activity = response.json()[activity_name]
        max_participants = activity["max_participants"]
        current_count = len(activity["participants"])
        
        # Fill the activity
        for i in range(current_count, max_participants):
            new_email = f"filler{i}@mergington.edu"
            client.post(f"/activities/{activity_name}/signup?email={new_email}")
        
        # Get first filler email to remove
        response = client.get("/activities")
        activity = response.json()[activity_name]
        email_to_remove = "filler" + str(current_count) + "@mergington.edu"
        new_applicant_email = "newapplicant@mergington.edu"

        # Act - Remove someone
        unsignup_response = client.delete(
            f"/activities/{activity_name}/signup?email={email_to_remove}"
        )
        
        # Act - New person tries to sign up
        signup_response = client.post(
            f"/activities/{activity_name}/signup?email={new_applicant_email}"
        )

        # Assert
        assert unsignup_response.status_code == 200
        assert signup_response.status_code == 200
        
        activities_response = client.get("/activities")
        activity = activities_response.json()[activity_name]
        assert email_to_remove not in activity["participants"]
        assert new_applicant_email in activity["participants"]

    def test_unsignup_with_special_characters_in_email(self, client, reset_activities):
        """
        Arrange: Email with special characters is registered
        Act: DELETE signup with URL-encoded email
        Assert: Student is correctly removed
        """
        # Arrange
        activity_name = "Chess Club"
        email = "special+char@mergington.edu"
        
        # First sign up the student
        client.post(f"/activities/{activity_name}/signup", params={"email": email})

        # Act
        response = client.delete(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )

        # Assert
        assert response.status_code == 200
        
        activities_response = client.get("/activities")
        activity = activities_response.json()[activity_name]
        assert email not in activity["participants"]
