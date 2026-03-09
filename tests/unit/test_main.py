"""Tests for main blueprint routes.

Tests basic pages like home/index.
"""

import pytest

@pytest.mark.unit
class TestIndexRoute:
    """Tests for index route."""

    def test_index_page_renders(self, client):
        """Test index page renders."""
        response = client.get("/")

        assert response.status_code == 200

    def test_index_page_accessible_without_authentication(self, client):
        """Test index page accessible without authentication."""
        response = client.get("/")

        assert response.status_code == 200
