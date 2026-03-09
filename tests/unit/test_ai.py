"""Tests for AI blueprint routes.

Tests AI endpoints, rate limiting, caching, and provider functions.
All AI provider calls are mocked to avoid hitting real APIs.
"""

import pytest
from unittest.mock import MagicMock, patch

from app.ai.routes import (
    build_linkedin_prompt,
    build_summary_prompt,
    build_tags_prompt,
    build_twitter_prompt,
    call_ai_provider,
    call_gemini,
    call_openai,
    check_rate_limit,
)
from app.models import SocialPost


@pytest.mark.unit
class TestRateLimiting:
    """Tests for rate limiting functionality."""

    def test_rate_limit_counter_starts_at_zero(self, client, sample_user):
        """Test rate limit counter starts at zero."""
        from flask_login import login_user

        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            with client.application.test_request_context():
                login_user(sample_user)
                assert check_rate_limit("summary") is True

    def test_rate_limit_increments_on_request(
        self, client, db, sample_post, sample_user
    ):  # pylint: disable=unused-argument
        """Test rate limit increments on each request."""
        from app.models import RateLimit

        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            with patch("app.ai.routes.call_ai_provider", return_value="Test summary"):
                # First request
                client.post(
                    "/ai/summary",
                    json={"post_id": sample_post.id},
                )

                # Check database entry
                entry = RateLimit.query.filter_by(
                    user_id=sample_user.id, endpoint="summary"
                ).first()
                assert entry is not None
                assert entry.request_count == 1

                # Second request
                sample_post.summary_cached = None
                db.session.commit()

                client.post(
                    "/ai/summary",
                    json={"post_id": sample_post.id},
                )

                # Check updated count
                db.session.refresh(entry)
                assert entry.request_count == 2

    def test_rate_limit_blocks_after_max_requests(
        self, client, db, sample_post, sample_user
    ):  # pylint: disable=unused-argument
        """Test rate limit blocks after max requests."""
        from app.models import RateLimit
        from datetime import datetime, timezone

        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            # Create rate limit entry at max
            entry = RateLimit(
                user_id=sample_user.id,
                endpoint="summary",
                request_count=10,  # MAX_REQUESTS
                window_start=datetime.now(timezone.utc).replace(tzinfo=None),
                window_duration=3600,
            )
            db.session.add(entry)
            db.session.commit()

            response = client.post(
                "/ai/summary",
                json={"post_id": sample_post.id},
            )

            assert response.status_code == 429
            assert b"Rate limit exceeded" in response.data

    def test_rate_limit_is_per_session(self, client, sample_post, sample_user):  # pylint: disable=unused-argument
        """Test rate limit is per-session."""
        # First session
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)
                sess["ai_request_count"] = 5

        # Second session (new client)
        client2 = client.application.test_client()
        with client2:
            with client2.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            with patch("app.ai.routes.call_ai_provider", return_value="Summary"):
                response = client2.post(
                    "/ai/summary",
                    json={"post_id": sample_post.id},
                )

                assert response.status_code == 200


@pytest.mark.unit
class TestSummaryEndpoint:
    """Tests for summary endpoint."""

    def test_summary_requires_authentication(self, client, sample_post):
        """Test summary requires authentication."""
        response = client.post(
            "/ai/summary",
            json={"post_id": sample_post.id},
        )

        assert response.status_code == 302
        assert "login" in response.location

    def test_summary_requires_post_id(self, client, sample_user):
        """Test summary requires post_id."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            response = client.post("/ai/summary", json={})

            assert response.status_code == 400
            assert b"post_id required" in response.data

    def test_summary_with_nonexistent_post(self, client, sample_user):
        """Test summary with non-existent post."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            response = client.post("/ai/summary", json={"post_id": 99999})

            assert response.status_code == 404
            assert b"Post not found" in response.data

    def test_summary_requires_post_ownership(
        self, client, db, sample_user, sample_user_2
    ):
        """Test summary requires post ownership."""
        # Create post for user 1
        from app.models import Post  # pylint: disable=import-outside-toplevel

        post = Post(
            user_id=sample_user.id,
            title="User 1 Post",
            slug="user-1-post",
            body_markdown="Content",
            body_html="<p>Content</p>",
        )
        db.session.add(post)
        db.session.commit()

        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user_2.id)

            response = client.post("/ai/summary", json={"post_id": post.id})

            assert response.status_code == 403
            assert b"Access denied" in response.data

    def test_summary_generates_new_summary_uncached(
        self, client, db, sample_post, sample_user
    ):
        """Test summary generates new summary (uncached)."""
        sample_post.summary_cached = None
        db.session.commit()

        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            with patch(
                "app.ai.routes.call_ai_provider", return_value="Test summary"
            ) as mock_ai:
                response = client.post("/ai/summary", json={"post_id": sample_post.id})

                assert response.status_code == 200
                data = response.get_json()
                assert data["summary"] == "Test summary"
                assert data["cached"] is False

                # Verify AI was called
                assert mock_ai.called

                # Verify cache was updated
                db.session.refresh(sample_post)
                assert sample_post.summary_cached == "Test summary"

    def test_summary_returns_cached_summary(self, client, db, sample_post, sample_user):
        """Test summary returns cached summary."""
        sample_post.summary_cached = "Cached summary"
        db.session.commit()

        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            with patch("app.ai.routes.call_ai_provider") as mock_ai:
                response = client.post("/ai/summary", json={"post_id": sample_post.id})

                assert response.status_code == 200
                data = response.get_json()
                assert data["summary"] == "Cached summary"
                assert data["cached"] is True

                # Verify AI was not called
                assert not mock_ai.called

    def test_summary_handles_ai_provider_failure(
        self, client, db, sample_post, sample_user
    ):
        """Test summary handles AI provider failure."""
        sample_post.summary_cached = None
        db.session.commit()

        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            with patch(
                "app.ai.routes.call_ai_provider",
                return_value="AI service unavailable. Please check API keys.",
            ):
                response = client.post("/ai/summary", json={"post_id": sample_post.id})

                assert response.status_code == 200
                data = response.get_json()
                assert "unavailable" in data["summary"].lower()


@pytest.mark.unit
class TestTagsEndpoint:
    """Tests for tags endpoint."""

    def test_tags_requires_authentication(self, client, sample_post):
        """Test tags requires authentication."""
        response = client.post("/ai/tags", json={"post_id": sample_post.id})

        assert response.status_code == 302

    def test_tags_requires_post_id(self, client, sample_user):
        """Test tags requires post_id."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            response = client.post("/ai/tags", json={})

            assert response.status_code == 400

    def test_tags_with_nonexistent_post(self, client, sample_user):
        """Test tags with non-existent post."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            response = client.post("/ai/tags", json={"post_id": 99999})

            assert response.status_code == 404

    def test_tags_requires_post_ownership(self, client, db, sample_user, sample_user_2):
        """Test tags requires post ownership."""
        from app.models import Post  # pylint: disable=import-outside-toplevel

        post = Post(
            user_id=sample_user.id,
            title="User 1 Post",
            slug="user-1-post-tags",
            body_markdown="Content",
            body_html="<p>Content</p>",
        )
        db.session.add(post)
        db.session.commit()

        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user_2.id)

            response = client.post("/ai/tags", json={"post_id": post.id})

            assert response.status_code == 403

    def test_tags_generates_new_suggestions_uncached(
        self, client, db, sample_post, sample_user
    ):
        """Test tags generates new suggestions (uncached)."""
        sample_post.ai_tags_cached = None
        db.session.commit()

        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            with patch(
                "app.ai.routes.call_ai_provider", return_value="python, flask, web"
            ) as mock_ai:
                response = client.post("/ai/tags", json={"post_id": sample_post.id})

                assert response.status_code == 200
                data = response.get_json()
                assert data["tags"] == "python, flask, web"
                assert data["cached"] is False

                assert mock_ai.called

                db.session.refresh(sample_post)
                assert sample_post.ai_tags_cached == "python, flask, web"

    def test_tags_returns_cached_suggestions(
        self, client, db, sample_post, sample_user
    ):
        """Test tags returns cached suggestions."""
        sample_post.ai_tags_cached = "cached, tags"
        db.session.commit()

        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            with patch("app.ai.routes.call_ai_provider") as mock_ai:
                response = client.post("/ai/tags", json={"post_id": sample_post.id})

                assert response.status_code == 200
                data = response.get_json()
                assert data["tags"] == "cached, tags"
                assert data["cached"] is True

                assert not mock_ai.called


@pytest.mark.unit
class TestLinkedInEndpoint:
    """Tests for LinkedIn endpoint."""

    def test_linkedin_requires_authentication(self, client, sample_post):
        """Test linkedin requires authentication."""
        response = client.post("/ai/linkedin", json={"post_id": sample_post.id})

        assert response.status_code == 302

    def test_linkedin_requires_post_id(self, client, sample_user):
        """Test linkedin requires post_id."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            response = client.post("/ai/linkedin", json={})

            assert response.status_code == 400

    def test_linkedin_with_nonexistent_post(self, client, sample_user):
        """Test linkedin with non-existent post."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            response = client.post("/ai/linkedin", json={"post_id": 99999})

            assert response.status_code == 404

    def test_linkedin_requires_post_ownership(
        self, client, db, sample_user, sample_user_2
    ):
        """Test linkedin requires post ownership."""
        from app.models import Post  # pylint: disable=import-outside-toplevel

        post = Post(
            user_id=sample_user.id,
            title="User 1 Post",
            slug="user-1-post-linkedin",
            body_markdown="Content",
            body_html="<p>Content</p>",
        )
        db.session.add(post)
        db.session.commit()

        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user_2.id)

            response = client.post("/ai/linkedin", json={"post_id": post.id})

            assert response.status_code == 403

    def test_linkedin_generates_content(self, client, sample_post, sample_user):  # pylint: disable=unused-argument
        """Test linkedin generates content."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            with patch(
                "app.ai.routes.call_ai_provider",
                return_value="LinkedIn formatted post",
            ):
                response = client.post("/ai/linkedin", json={"post_id": sample_post.id})

                assert response.status_code == 200
                data = response.get_json()
                assert data["linkedin"] == "LinkedIn formatted post"

    def test_linkedin_saves_as_social_post(self, client, sample_post, sample_user):  # pylint: disable=unused-argument
        """Test linkedin saves as SocialPost."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            with patch(
                "app.ai.routes.call_ai_provider", return_value="LinkedIn content"
            ):
                client.post("/ai/linkedin", json={"post_id": sample_post.id})

                social_post = SocialPost.query.filter_by(
                    post_id=sample_post.id, platform="linkedin"
                ).first()

                assert social_post is not None
                assert social_post.content == "LinkedIn content"

    def test_linkedin_updates_existing_social_post(
        self, client, db, sample_post, sample_user
    ):
        """Test linkedin updates existing SocialPost."""
        # Create existing social post
        existing = SocialPost(
            post_id=sample_post.id, platform="linkedin", content="Old content"
        )
        db.session.add(existing)
        db.session.commit()
        existing_id = existing.id

        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            with patch("app.ai.routes.call_ai_provider", return_value="New content"):
                client.post("/ai/linkedin", json={"post_id": sample_post.id})

                # Verify same record was updated
                social_post = db.session.get(SocialPost, existing_id)
                assert social_post.content == "New content"

                # Verify no duplicate was created
                count = SocialPost.query.filter_by(
                    post_id=sample_post.id, platform="linkedin"
                ).count()
                assert count == 1


@pytest.mark.unit
class TestTwitterEndpoint:
    """Tests for Twitter endpoint."""

    def test_twitter_requires_authentication(self, client, sample_post):
        """Test twitter requires authentication."""
        response = client.post("/ai/twitter", json={"post_id": sample_post.id})

        assert response.status_code == 302

    def test_twitter_requires_post_id(self, client, sample_user):
        """Test twitter requires post_id."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            response = client.post("/ai/twitter", json={})

            assert response.status_code == 400

    def test_twitter_with_nonexistent_post(self, client, sample_user):
        """Test twitter with non-existent post."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            response = client.post("/ai/twitter", json={"post_id": 99999})

            assert response.status_code == 404

    def test_twitter_requires_post_ownership(
        self, client, db, sample_user, sample_user_2
    ):
        """Test twitter requires post ownership."""
        from app.models import Post  # pylint: disable=import-outside-toplevel

        post = Post(
            user_id=sample_user.id,
            title="User 1 Post",
            slug="user-1-post-twitter",
            body_markdown="Content",
            body_html="<p>Content</p>",
        )
        db.session.add(post)
        db.session.commit()

        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user_2.id)

            response = client.post("/ai/twitter", json={"post_id": post.id})

            assert response.status_code == 403

    def test_twitter_generates_thread(self, client, sample_post, sample_user):  # pylint: disable=unused-argument
        """Test twitter generates thread."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            with patch(
                "app.ai.routes.call_ai_provider",
                return_value="1/ First tweet\n2/ Second tweet",
            ):
                response = client.post("/ai/twitter", json={"post_id": sample_post.id})

                assert response.status_code == 200
                data = response.get_json()
                assert "1/ First tweet" in data["twitter"]

    def test_twitter_saves_as_social_post(self, client, sample_post, sample_user):  # pylint: disable=unused-argument
        """Test twitter saves as SocialPost."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            with patch(
                "app.ai.routes.call_ai_provider", return_value="Twitter content"
            ):
                client.post("/ai/twitter", json={"post_id": sample_post.id})

                social_post = SocialPost.query.filter_by(
                    post_id=sample_post.id, platform="twitter"
                ).first()

                assert social_post is not None
                assert social_post.content == "Twitter content"

    def test_twitter_updates_existing_social_post(
        self, client, db, sample_post, sample_user
    ):
        """Test twitter updates existing SocialPost."""
        existing = SocialPost(
            post_id=sample_post.id, platform="twitter", content="Old thread"
        )
        db.session.add(existing)
        db.session.commit()
        existing_id = existing.id

        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            with patch("app.ai.routes.call_ai_provider", return_value="New thread"):
                client.post("/ai/twitter", json={"post_id": sample_post.id})

                social_post = db.session.get(SocialPost, existing_id)
                assert social_post.content == "New thread"

                count = SocialPost.query.filter_by(
                    post_id=sample_post.id, platform="twitter"
                ).count()
                assert count == 1


@pytest.mark.unit
class TestAIProviderHelpers:
    """Tests for AI provider helper functions."""

    def test_call_openai_with_valid_key(self):
        """Test call_openai with valid API key (mocked)."""
        mock_response = MagicMock()
        mock_response.choices = [
            MagicMock(message=MagicMock(content="OpenAI response"))
        ]

        with patch.dict("os.environ", {"OPENAI_API_KEY": "test-key"}):
            with patch("app.ai.routes.OpenAI") as mock_openai_class:
                mock_client = MagicMock()
                mock_client.chat.completions.create.return_value = mock_response
                mock_openai_class.return_value = mock_client

                result = call_openai("test prompt")

                assert result == "OpenAI response"
                assert mock_client.chat.completions.create.called

    def test_call_openai_with_missing_key(self):
        """Test call_openai with missing API key."""
        with patch.dict("os.environ", {}, clear=True):
            result = call_openai("test prompt")
            assert result is None

    def test_call_openai_handles_api_errors(self):
        """Test call_openai handles API errors."""
        from openai import APIError  # pylint: disable=import-outside-toplevel
        from app.ai.exceptions import AIProviderError  # pylint: disable=import-outside-toplevel

        with patch.dict("os.environ", {"OPENAI_API_KEY": "test-key"}):
            with patch("app.ai.routes.OpenAI") as mock_openai_class:
                mock_client = MagicMock()
                # Create a mock request object for APIError
                mock_request = MagicMock()
                mock_client.chat.completions.create.side_effect = APIError(
                    "API Error", request=mock_request, body=None
                )
                mock_openai_class.return_value = mock_client

                with pytest.raises(AIProviderError) as exc_info:
                    call_openai("test prompt")
                assert "OpenAI API error" in str(exc_info.value)

    def test_call_gemini_with_valid_key(self):
        """Test call_gemini with valid API key (mocked)."""
        mock_response = MagicMock()
        mock_response.text = "Gemini response"

        with patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"}):
            with patch("app.ai.routes.genai.configure"):
                with patch("app.ai.routes.genai.GenerativeModel") as mock_model_class:
                    mock_model = MagicMock()
                    mock_model.generate_content.return_value = mock_response
                    mock_model_class.return_value = mock_model

                    result = call_gemini("test prompt")

                    assert result == "Gemini response"

    def test_call_gemini_with_missing_key(self):
        """Test call_gemini with missing API key."""
        with patch.dict("os.environ", {}, clear=True):
            result = call_gemini("test prompt")
            assert result is None

    def test_call_gemini_handles_api_errors(self):
        """Test call_gemini handles API errors."""
        from google.api_core import exceptions  # pylint: disable=import-outside-toplevel
        from app.ai.exceptions import AIProviderError  # pylint: disable=import-outside-toplevel

        with patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"}):
            with patch("app.ai.routes.genai.configure"):
                with patch("app.ai.routes.genai.GenerativeModel") as mock_model_class:
                    mock_model = MagicMock()
                    mock_model.generate_content.side_effect = exceptions.GoogleAPIError(
                        "Error"
                    )
                    mock_model_class.return_value = mock_model

                    with pytest.raises(AIProviderError) as exc_info:
                        call_gemini("test prompt")
                    assert "Gemini API error" in str(exc_info.value)

    def test_call_ai_provider_tries_openai_first(self):
        """Test call_ai_provider tries OpenAI first."""
        with patch("app.ai.routes.call_openai", return_value="OpenAI response"):
            with patch("app.ai.routes.call_gemini") as mock_gemini:
                result = call_ai_provider("test prompt")

                assert result == "OpenAI response"
                assert not mock_gemini.called

    def test_call_ai_provider_falls_back_to_gemini(self):
        """Test call_ai_provider falls back to Gemini."""
        with patch("app.ai.routes.call_openai", return_value=None):
            with patch("app.ai.routes.call_gemini", return_value="Gemini response"):
                result = call_ai_provider("test prompt")

                assert result == "Gemini response"

    def test_call_ai_provider_returns_error_when_both_fail(self):
        """Test call_ai_provider raises error when both providers have no API keys."""
        from app.ai.exceptions import MissingAPIKeyError  # pylint: disable=import-outside-toplevel

        with patch("app.ai.routes.call_openai", return_value=None):
            with patch("app.ai.routes.call_gemini", return_value=None):
                with pytest.raises(MissingAPIKeyError) as exc_info:
                    call_ai_provider("test prompt")
                assert "No AI API keys configured" in str(exc_info.value)


@pytest.mark.unit
class TestPromptBuilders:
    """Tests for prompt builder functions."""

    def test_build_summary_prompt(self, sample_post):
        """Test build_summary_prompt."""
        prompt = build_summary_prompt(sample_post)

        assert sample_post.title in prompt
        assert sample_post.body_markdown in prompt
        assert "Summarize" in prompt or "Summary" in prompt

    def test_build_tags_prompt(self, sample_post):
        """Test build_tags_prompt."""
        prompt = build_tags_prompt(sample_post)

        assert sample_post.title in prompt
        assert sample_post.body_markdown in prompt
        assert "tag" in prompt.lower()

    def test_build_linkedin_prompt(self, sample_post):
        """Test build_linkedin_prompt."""
        prompt = build_linkedin_prompt(sample_post)

        assert "LinkedIn" in prompt
        assert sample_post.title in prompt
        assert sample_post.body_markdown in prompt

    def test_build_twitter_prompt(self, sample_post):
        """Test build_twitter_prompt."""
        prompt = build_twitter_prompt(sample_post)

        assert "Twitter" in prompt or "thread" in prompt.lower()
        assert "280" in prompt
        assert sample_post.title in prompt
        assert sample_post.body_markdown in prompt
