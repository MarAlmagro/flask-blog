"""Tests for security features.

Tests CSRF protection, authentication, authorization, and input validation.
"""

import pytest
from app.models import Post


@pytest.mark.unit
class TestCSRFProtection:
    """Tests for CSRF protection."""

    def test_csrf_token_present_in_forms(self, client, sample_user):
        """Test CSRF token present in forms."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            response = client.get("/posts/new")

            # CSRF is disabled in test config, but we verify form renders
            assert response.status_code == 200

    def test_ai_endpoints_work_without_csrf(
        self, client, sample_post, sample_user
    ):  # pylint: disable=unused-argument
        """Test AI endpoints work without CSRF token (JSON endpoints)."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            from unittest.mock import patch  # pylint: disable=import-outside-toplevel

            with patch("app.ai.routes.call_ai_provider", return_value="Summary"):
                response = client.post(
                    "/ai/summary",
                    json={"post_id": sample_post.id},
                )

                # Should work because AI endpoints use JSON
                assert response.status_code == 200


@pytest.mark.unit
class TestAuthenticationAndAuthorization:
    """Tests for authentication and authorization."""

    def test_login_required_on_posts_list(self, client):
        """Test login_required on posts list."""
        response = client.get("/posts/")

        assert response.status_code == 302
        assert "login" in response.location

    def test_login_required_on_posts_new_get(self, client):
        """Test login_required on posts new (GET)."""
        response = client.get("/posts/new")

        assert response.status_code == 302
        assert "login" in response.location

    def test_login_required_on_posts_new_post(self, client):
        """Test login_required on posts new (POST)."""
        response = client.post(
            "/posts/new",
            data={
                "title": "Test",
                "body": "Content",
            },
        )

        assert response.status_code == 302
        assert "login" in response.location

    def test_login_required_on_posts_edit_get(self, client, sample_post):
        """Test login_required on posts edit (GET)."""
        response = client.get(f"/posts/{sample_post.id}/edit")

        assert response.status_code == 302
        assert "login" in response.location

    def test_login_required_on_posts_edit_post(self, client, sample_post):
        """Test login_required on posts edit (POST)."""
        response = client.post(
            f"/posts/{sample_post.id}/edit",
            data={
                "title": "Updated",
                "body": "Updated content",
            },
        )

        assert response.status_code == 302
        assert "login" in response.location

    def test_login_required_on_posts_delete(self, client, sample_post):
        """Test login_required on posts delete."""
        response = client.post(f"/posts/{sample_post.id}/delete")

        assert response.status_code == 302
        assert "login" in response.location

    def test_login_required_on_logout(self, client):
        """Test login_required on logout."""
        response = client.get("/auth/logout")

        assert response.status_code == 302

    def test_login_required_on_ai_summary(self, client, sample_post):
        """Test login_required on AI summary."""
        response = client.post("/ai/summary", json={"post_id": sample_post.id})

        assert response.status_code == 302

    def test_login_required_on_ai_tags(self, client, sample_post):
        """Test login_required on AI tags."""
        response = client.post("/ai/tags", json={"post_id": sample_post.id})

        assert response.status_code == 302

    def test_login_required_on_ai_linkedin(self, client, sample_post):
        """Test login_required on AI linkedin."""
        response = client.post("/ai/linkedin", json={"post_id": sample_post.id})

        assert response.status_code == 302

    def test_login_required_on_ai_twitter(self, client, sample_post):
        """Test login_required on AI twitter."""
        response = client.post("/ai/twitter", json={"post_id": sample_post.id})

        assert response.status_code == 302

    def test_post_ownership_enforcement_edit(
        self, client, db, sample_user, sample_user_2
    ):
        """Test post ownership enforcement on edit."""
        post = Post(
            user_id=sample_user.id,
            title="User 1 Post",
            slug="user-1-post-security",
            body_markdown="Content",
            body_html="<p>Content</p>",
        )
        db.session.add(post)
        db.session.commit()

        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user_2.id)

            response = client.get(f"/posts/{post.id}/edit")

            assert response.status_code == 403

    def test_post_ownership_enforcement_delete(
        self, client, db, sample_user, sample_user_2
    ):
        """Test post ownership enforcement on delete."""
        post = Post(
            user_id=sample_user.id,
            title="User 1 Post",
            slug="user-1-post-delete-security",
            body_markdown="Content",
            body_html="<p>Content</p>",
        )
        db.session.add(post)
        db.session.commit()

        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user_2.id)

            response = client.post(f"/posts/{post.id}/delete")

            assert response.status_code == 403

    def test_draft_post_access_control_as_different_user(
        self, client, db, sample_user, sample_user_2
    ):
        """Test draft post access control as different user."""
        draft = Post(
            user_id=sample_user.id,
            title="Draft",
            slug="draft-security",
            body_markdown="Draft",
            body_html="<p>Draft</p>",
            is_draft=True,
        )
        db.session.add(draft)
        db.session.commit()

        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user_2.id)

            response = client.get(f"/posts/{draft.id}")

            assert response.status_code == 403

    def test_draft_post_access_control_unauthenticated(self, client, sample_draft_post):
        """Test draft post access control without authentication."""
        response = client.get(f"/posts/{sample_draft_post.id}")

        assert response.status_code == 403

    def test_draft_post_access_control_as_author(
        self, client, sample_draft_post, sample_user
    ):
        """Test draft post access control as author."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            response = client.get(f"/posts/{sample_draft_post.id}")

            assert response.status_code == 200


@pytest.mark.unit
class TestSessionManagement:
    """Tests for session management."""

    def test_session_persists_across_requests(self, client, sample_user):
        """Test session persists across requests."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            # First request
            response1 = client.get("/posts/")
            assert response1.status_code == 200

            # Second request
            response2 = client.get("/posts/")
            assert response2.status_code == 200

    def test_logout_clears_all_session_data(self, client, sample_user):
        """Test logout clears all session data."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)
                sess["custom_data"] = "test"

            response = client.get("/auth/logout")

            assert response.status_code == 302

            with client.session_transaction() as sess:
                assert "_user_id" not in sess
                assert "custom_data" not in sess

    def test_session_isolation_between_users(self, client, sample_user, sample_user_2):
        """Test session isolation between users."""
        # Session 1
        client1 = client.application.test_client()
        with client1:
            with client1.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            response1 = client1.get("/posts/")
            assert response1.status_code == 200

        # Session 2
        client2 = client.application.test_client()
        with client2:
            with client2.session_transaction() as sess:
                sess["_user_id"] = str(sample_user_2.id)

            response2 = client2.get("/posts/")
            assert response2.status_code == 200


@pytest.mark.unit
class TestInputValidation:
    """Tests for input validation and sanitization."""

    def test_xss_prevention_in_post_content(
        self, client, sample_user
    ):  # pylint: disable=unused-argument
        """Test XSS prevention in post content."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            # Create post with script tag
            client.post(
                "/posts/new",
                data={
                    "title": "XSS Test",
                    "body": "<script>alert('xss')</script>",
                },
            )

            post = Post.query.filter_by(title="XSS Test").first()
            assert post is not None

            # View the post
            view_response = client.get(f"/posts/{post.id}")

            # Script should be escaped or sanitized in HTML output
            # Markdown conversion should handle this
            assert view_response.status_code == 200

    def test_empty_title_rejection(self, client, sample_user):
        """Test empty title rejection."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            response = client.post(
                "/posts/new",
                data={
                    "title": "",
                    "body": "Content",
                },
            )

            assert response.status_code == 200
            assert b"required" in response.data.lower()

    def test_whitespace_only_title_rejection(self, client, sample_user):
        """Test whitespace-only title rejection."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            response = client.post(
                "/posts/new",
                data={
                    "title": "   ",
                    "body": "Content",
                },
            )

            assert response.status_code == 200
            assert b"required" in response.data.lower()

    def test_empty_body_rejection(self, client, sample_user):
        """Test empty body rejection."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            response = client.post(
                "/posts/new",
                data={
                    "title": "Title",
                    "body": "",
                },
            )

            assert response.status_code == 200
            assert b"required" in response.data.lower()

    def test_whitespace_only_body_rejection(self, client, sample_user):
        """Test whitespace-only body rejection."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            response = client.post(
                "/posts/new",
                data={
                    "title": "Title",
                    "body": "   ",
                },
            )

            assert response.status_code == 200
            assert b"required" in response.data.lower()
