import pytest


class TestGetActivities:
    """Test suite for GET /activities endpoint."""

    def test_get_activities_success(self, client, reset_activities):
        """
        Arrange: Client is ready
        Act: Make GET request to /activities
        Assert: Response is 200 and returns activities dict
        """
        # Arrange
        # (client and reset_activities fixtures are already set up)

        # Act
        response = client.get("/activities")

        # Assert
        assert response.status_code == 200
        activities = response.json()
        assert isinstance(activities, dict)
        assert len(activities) > 0

    def test_get_activities_has_expected_structure(self, client, reset_activities):
        """
        Arrange: Expected activity fields are known
        Act: Make GET request to /activities
        Assert: Response contains activities with required fields
        """
        # Arrange
        expected_fields = {"description", "schedule", "max_participants", "participants"}

        # Act
        response = client.get("/activities")
        activities = response.json()

        # Assert
        assert response.status_code == 200
        for activity_name, activity_data in activities.items():
            assert isinstance(activity_name, str)
            assert isinstance(activity_data, dict)
            assert expected_fields.issubset(activity_data.keys())
            assert isinstance(activity_data["participants"], list)
            assert isinstance(activity_data["max_participants"], int)

    def test_get_activities_includes_chess_club(self, client, reset_activities):
        """
        Arrange: Chess Club is a known activity
        Act: Make GET request to /activities
        Assert: Chess Club is in the response
        """
        # Arrange
        expected_activity = "Chess Club"

        # Act
        response = client.get("/activities")
        activities = response.json()

        # Assert
        assert response.status_code == 200
        assert expected_activity in activities
        assert "Learn strategies" in activities[expected_activity]["description"]
