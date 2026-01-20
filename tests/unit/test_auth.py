"""Tests for authentication routes.

Tests OAuth login flow, callback handling, and logout functionality.
"""

import pytest
from unittest.mock import patch

from authlib.integrations.base_client.errors import OAuthError
from flask import redirect

from app.models import User


@pytest.mark.unit
class TestOAuthLoginFlow:
    """Tests for OAuth login flow."""

    def test_login_route_redirects_to_google(self, client):
        """Test login route redirects to Google."""
        with patch("app.auth.routes.oauth.google.authorize_redirect") as mock_redirect:
            # Return a proper Flask redirect response
            mock_redirect.return_value = redirect(
                "https://accounts.google.com/o/oauth2/auth"
            )
            response = client.get("/auth/login")

            assert mock_redirect.called
            assert response.status_code == 302

    def test_login_google_route_redirects_to_google(self, client):
        """Test login/google route redirects to Google."""
        with patch("app.auth.routes.oauth.google.authorize_redirect") as mock_redirect:
            # Return a proper Flask redirect response
            mock_redirect.return_value = redirect(
                "https://accounts.google.com/o/oauth2/auth"
            )
            response = client.get("/auth/login/google")

            assert mock_redirect.called
            assert response.status_code == 302


@pytest.mark.unit
class TestOAuthCallback:
    """Tests for OAuth callback handling."""

    def test_callback_with_valid_token_creates_user(
        self, client, db
    ):  # pylint: disable=unused-argument
        """Test OAuth callback with valid token creates new user."""
        mock_token = {
            "userinfo": {
                "sub": "google_new_user",
                "email": "newuser@example.com",
                "name": "New User",
                "picture": "https://example.com/pic.jpg",
            }
        }

        with patch(
            "app.auth.routes.oauth.google.authorize_access_token",
            return_value=mock_token,
        ):
            response = client.get("/auth/callback/google")

            assert response.status_code == 302
            assert response.location.endswith("/posts/")

            user = User.query.filter_by(google_sub="google_new_user").first()
            assert user is not None
            assert user.email == "newuser@example.com"
            assert user.name == "New User"
            assert user.avatar_url == "https://example.com/pic.jpg"

    def test_callback_updates_existing_user(self, client, db, sample_user):
        """Test OAuth callback updates existing user."""
        original_email = sample_user.email
        mock_token = {
            "userinfo": {
                "sub": sample_user.google_sub,
                "email": "updated@example.com",
                "name": "Updated Name",
                "picture": "https://example.com/new.jpg",
            }
        }

        with patch(
            "app.auth.routes.oauth.google.authorize_access_token",
            return_value=mock_token,
        ):
            response = client.get("/auth/callback/google")

            assert response.status_code == 302

            db.session.refresh(sample_user)
            assert sample_user.email == "updated@example.com"
            assert sample_user.name == "Updated Name"
            assert sample_user.avatar_url == "https://example.com/new.jpg"
            assert sample_user.email != original_email

    def test_callback_with_missing_userinfo_redirects_home(self, client):
        """Test OAuth callback with missing userinfo redirects home."""
        mock_token = {}

        with patch(
            "app.auth.routes.oauth.google.authorize_access_token",
            return_value=mock_token,
        ):
            response = client.get("/auth/callback/google")

            assert response.status_code == 302
            assert response.location.endswith("/")

    def test_callback_with_incomplete_userinfo_redirects_home(self, client):
        """Test OAuth callback with incomplete userinfo redirects home."""
        mock_token = {
            "userinfo": {
                "sub": "google_123",
                # Missing email and name
            }
        }

        with patch(
            "app.auth.routes.oauth.google.authorize_access_token",
            return_value=mock_token,
        ):
            response = client.get("/auth/callback/google")

            assert response.status_code == 302
            assert response.location.endswith("/")

    def test_callback_with_oauth_error_redirects_home(self, client):
        """Test OAuth callback with OAuthError redirects home."""
        with patch(
            "app.auth.routes.oauth.google.authorize_access_token",
            side_effect=OAuthError(),
        ):
            response = client.get("/auth/callback/google")

            assert response.status_code == 302
            assert response.location.endswith("/")


@pytest.mark.unit
class TestDevelopmentBypass:
    """Tests for development bypass functionality."""

    def test_development_bypass_with_existing_user(
        self, client, sample_user, app
    ):  # pylint: disable=unused-argument
        """Test development bypass with existing user."""
        app.config["OAUTH_BYPASS"] = True

        with client:
            response = client.get(
                f"/auth/callback/google?test_user={sample_user.email}"
            )

            assert response.status_code == 302
            assert response.location.endswith("/posts/")

    def test_development_bypass_with_nonexistent_user(self, client, app):
        """Test development bypass with non-existent user."""
        app.config["OAUTH_BYPASS"] = True

        response = client.get("/auth/callback/google?test_user=nonexistent@example.com")

        assert response.status_code == 302
        assert response.location.endswith("/")

    def test_development_bypass_disabled_in_production(
        self, client, sample_user
    ):  # pylint: disable=unused-argument
        """Test development bypass disabled when DEBUG is False."""
        mock_token = {
            "userinfo": {
                "sub": "google_prod",
                "email": "prod@example.com",
                "name": "Prod User",
            }
        }

        with patch(
            "app.auth.routes.oauth.google.authorize_access_token",
            return_value=mock_token,
        ):
            response = client.get(
                f"/auth/callback/google?test_user={sample_user.email}"
            )

            # Should use OAuth flow, not bypass
            assert response.status_code == 302
            # Verify new user was created via OAuth, not bypass
            user = User.query.filter_by(google_sub="google_prod").first()
            assert user is not None


@pytest.mark.unit
class TestLogout:
    """Tests for logout functionality."""

    def test_logout_clears_session(self, client, sample_user):
        """Test logout clears session."""
        with client:
            # Log in user
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            response = client.get("/auth/logout")

            assert response.status_code == 302
            assert response.location.endswith("/")

            # Verify session is cleared
            with client.session_transaction() as sess:
                assert "_user_id" not in sess

    def test_logout_requires_authentication(self, client):
        """Test logout requires authentication."""
        response = client.get("/auth/logout")

        # Should redirect to login page
        assert response.status_code == 302
        assert "login" in response.location or response.location.endswith(
            "?next=%2Fauth%2Flogout"
        )
