import pytest


class TestIntegration:
    """Integration test suite for complete workflows."""

    def test_full_signup_workflow(self, client, reset_activities):
        """
        Arrange: Clean state with activities
        Act: Sign up student, verify in list, unregister, verify removed
        Assert: All state changes are reflected correctly
        """
        # Arrange
        activity_name = "Chess Club"
        email = "workflow@mergington.edu"
        
        # Get initial state
        initial_response = client.get("/activities")
        initial_activity = initial_response.json()[activity_name]
        initial_count = len(initial_activity["participants"])

        # Act 1 - Sign up
        signup_response = client.post(
            f"/activities/{activity_name}/signup?email={email}"
        )

        # Assert 1
        assert signup_response.status_code == 200
        
        # Verify in list
        list_response = client.get("/activities")
        after_signup_activity = list_response.json()[activity_name]
        assert email in after_signup_activity["participants"]
        assert len(after_signup_activity["participants"]) == initial_count + 1

        # Act 2 - Unregister
        unsignup_response = client.delete(
            f"/activities/{activity_name}/signup?email={email}"
        )

        # Assert 2
        assert unsignup_response.status_code == 200
        
        # Verify removed from list
        final_response = client.get("/activities")
        final_activity = final_response.json()[activity_name]
        assert email not in final_activity["participants"]
        assert len(final_activity["participants"]) == initial_count

    def test_multiple_signups_same_activity(self, client, reset_activities):
        """
        Arrange: Multiple students want to sign up for same activity
        Act: Multiple students sign up
        Assert: All students are registered and participant count is correct
        """
        # Arrange
        activity_name = "Programming Class"
        emails = [
            "student1@mergington.edu",
            "student2@mergington.edu",
            "student3@mergington.edu",
        ]
        
        # Get initial count
        response = client.get("/activities")
        initial_count = len(response.json()[activity_name]["participants"])

        # Act - Sign up all students
        responses = []
        for email in emails:
            response = client.post(
                f"/activities/{activity_name}/signup?email={email}"
            )
            responses.append(response)

        # Assert - All signups successful
        for response in responses:
            assert response.status_code == 200

        # Assert - All students in participant list
        final_response = client.get("/activities")
        activity = final_response.json()[activity_name]
        for email in emails:
            assert email in activity["participants"]
        
        # Assert - Correct total count
        assert len(activity["participants"]) == initial_count + len(emails)

    def test_signup_unsignup_cycle(self, client, reset_activities):
        """
        Arrange: Student signs up and down multiple times
        Act: Cycle signup/unsignup 3 times
        Assert: No duplicate entries, correct final state
        """
        # Arrange
        activity_name = "Art Club"
        email = "cycler@mergington.edu"
        cycles = 3

        # Get initial state
        response = client.get("/activities")
        initial_count = len(response.json()[activity_name]["participants"])

        # Act & Assert - Cycle multiple times
        for i in range(cycles):
            # Sign up
            signup_response = client.post(
                f"/activities/{activity_name}/signup?email={email}"
            )
            assert signup_response.status_code == 200
            
            # Verify in list
            response = client.get("/activities")
            activity = response.json()[activity_name]
            assert email in activity["participants"]
            assert activity["participants"].count(email) == 1  # No duplicates
            
            # Unsign up
            unsignup_response = client.delete(
                f"/activities/{activity_name}/signup?email={email}"
            )
            assert unsignup_response.status_code == 200
            
            # Verify removed from list
            response = client.get("/activities")
            activity = response.json()[activity_name]
            assert email not in activity["participants"]

        # Final state should be same as initial
        final_response = client.get("/activities")
        final_count = len(final_response.json()[activity_name]["participants"])
        assert final_count == initial_count

    def test_student_in_multiple_activities(self, client, reset_activities):
        """
        Arrange: Single student signs up for multiple activities
        Act: Student signs up for 3 different activities
        Assert: Student appears in all 3 activities with no conflicts
        """
        # Arrange
        email = "multiclub@mergington.edu"
        activities = ["Chess Club", "Programming Class", "Art Club"]
        
        # Get initial state
        response = client.get("/activities")
        initial_counts = {
            activity: len(response.json()[activity]["participants"])
            for activity in activities
        }

        # Act - Sign up for all activities
        responses = []
        for activity in activities:
            response = client.post(
                f"/activities/{activity}/signup?email={email}"
            )
            responses.append(response)

        # Assert - All signups successful
        for response in responses:
            assert response.status_code == 200

        # Assert - Student in all activities
        final_response = client.get("/activities")
        final_data = final_response.json()
        for activity in activities:
            assert email in final_data[activity]["participants"]
            assert len(final_data[activity]["participants"]) == initial_counts[activity] + 1
