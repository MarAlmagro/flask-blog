"""Tests for database models.

Tests User, Post, Tag, and SocialPost models including relationships
and constraints.
"""

import pytest
from sqlalchemy.exc import IntegrityError

from app.models import Post, SocialPost, Tag, User


@pytest.mark.unit
class TestUserModel:
    """Tests for User model."""

    def test_user_creation_with_all_fields(self, db):
        """Test user creation with all required fields."""
        user = User(
            google_sub="google_123",
            email="user@example.com",
            name="Test User",
            avatar_url="https://example.com/avatar.jpg",
        )
        db.session.add(user)
        db.session.commit()

        assert user.id is not None
        assert user.google_sub == "google_123"
        assert user.email == "user@example.com"
        assert user.name == "Test User"
        assert user.avatar_url == "https://example.com/avatar.jpg"
        assert user.created_at is not None
        assert user.updated_at is not None

    def test_user_creation_without_avatar(self, db):
        """Test user creation with optional avatar_url."""
        user = User(google_sub="google_456", email="user2@example.com", name="User Two")
        db.session.add(user)
        db.session.commit()

        assert user.id is not None
        assert user.avatar_url is None

    def test_google_sub_uniqueness_constraint(self, db):
        """Test google_sub uniqueness constraint."""
        user1 = User(
            google_sub="google_unique", email="user1@example.com", name="User One"
        )
        db.session.add(user1)
        db.session.commit()

        user2 = User(
            google_sub="google_unique", email="user2@example.com", name="User Two"
        )
        db.session.add(user2)

        with pytest.raises(IntegrityError):
            db.session.commit()

    def test_get_id_returns_string(self, sample_user):
        """Test get_id() returns string ID."""
        user_id = sample_user.get_id()
        assert isinstance(user_id, str)
        assert user_id == str(sample_user.id)

    def test_is_authenticated_returns_true(self, sample_user):
        """Test is_authenticated() returns True."""
        assert sample_user.is_authenticated() is True

    def test_is_active_returns_true(self, sample_user):
        """Test is_active() returns True."""
        assert sample_user.is_active() is True

    def test_is_anonymous_returns_false(self, sample_user):
        """Test is_anonymous() returns False."""
        assert sample_user.is_anonymous() is False

    def test_user_post_relationship(self, db, sample_user):
        """Test user-post relationship."""
        post1 = Post(
            user_id=sample_user.id,
            title="Post 1",
            slug="post-1",
            body_markdown="Content 1",
            body_html="<p>Content 1</p>",
        )
        post2 = Post(
            user_id=sample_user.id,
            title="Post 2",
            slug="post-2",
            body_markdown="Content 2",
            body_html="<p>Content 2</p>",
        )
        db.session.add(post1)
        db.session.add(post2)
        db.session.commit()

        assert len(sample_user.posts) == 2
        assert post1 in sample_user.posts
        assert post2 in sample_user.posts
        assert post1.author == sample_user
        assert post2.author == sample_user


@pytest.mark.unit
class TestPostModel:
    """Tests for Post model."""

    def test_post_creation_with_required_fields(self, db, sample_user):
        """Test post creation with required fields."""
        post = Post(
            user_id=sample_user.id,
            title="New Post",
            slug="new-post",
            body_markdown="# Heading\n\nContent",
            body_html="<h1>Heading</h1>\n<p>Content</p>",
        )
        db.session.add(post)
        db.session.commit()

        assert post.id is not None
        assert post.user_id == sample_user.id
        assert post.title == "New Post"
        assert post.slug == "new-post"
        assert post.body_markdown == "# Heading\n\nContent"
        assert post.body_html == "<h1>Heading</h1>\n<p>Content</p>"
        assert post.is_draft is True
        assert post.created_at is not None
        assert post.updated_at is not None

    def test_slug_uniqueness_constraint(self, db, sample_user):
        """Test slug uniqueness constraint."""
        post1 = Post(
            user_id=sample_user.id,
            title="Post",
            slug="unique-slug",
            body_markdown="Content",
            body_html="<p>Content</p>",
        )
        db.session.add(post1)
        db.session.commit()

        post2 = Post(
            user_id=sample_user.id,
            title="Post",
            slug="unique-slug",
            body_markdown="Content",
            body_html="<p>Content</p>",
        )
        db.session.add(post2)

        with pytest.raises(IntegrityError):
            db.session.commit()

    def test_draft_vs_published_state(self, db, sample_user):
        """Test draft vs published state."""
        draft = Post(
            user_id=sample_user.id,
            title="Draft",
            slug="draft",
            body_markdown="Draft content",
            body_html="<p>Draft content</p>",
            is_draft=True,
        )
        published = Post(
            user_id=sample_user.id,
            title="Published",
            slug="published",
            body_markdown="Published content",
            body_html="<p>Published content</p>",
            is_draft=False,
        )
        db.session.add(draft)
        db.session.add(published)
        db.session.commit()

        assert draft.is_draft is True
        assert published.is_draft is False

    def test_markdown_and_html_fields(self, db, sample_user):
        """Test markdown and HTML fields persist independently."""
        markdown_text = "# Title\n\n**Bold text**"
        html_text = "<h1>Title</h1>\n<p><strong>Bold text</strong></p>"

        post = Post(
            user_id=sample_user.id,
            title="Test",
            slug="test",
            body_markdown=markdown_text,
            body_html=html_text,
        )
        db.session.add(post)
        db.session.commit()

        retrieved_post = db.session.get(Post, post.id)
        assert retrieved_post.body_markdown == markdown_text
        assert retrieved_post.body_html == html_text

    def test_ai_cache_fields_nullable(self, db, sample_user):
        """Test AI cache fields are nullable."""
        post = Post(
            user_id=sample_user.id,
            title="Test",
            slug="test",
            body_markdown="Content",
            body_html="<p>Content</p>",
        )
        db.session.add(post)
        db.session.commit()

        assert post.summary_cached is None
        assert post.ai_tags_cached is None

    def test_ai_cache_invalidation(self, db, sample_user):
        """Test cache invalidation (set to None)."""
        post = Post(
            user_id=sample_user.id,
            title="Test",
            slug="test",
            body_markdown="Content",
            body_html="<p>Content</p>",
            summary_cached="Cached summary",
            ai_tags_cached="tag1, tag2",
        )
        db.session.add(post)
        db.session.commit()

        post.summary_cached = None
        post.ai_tags_cached = None
        db.session.commit()

        retrieved_post = db.session.get(Post, post.id)
        assert retrieved_post.summary_cached is None
        assert retrieved_post.ai_tags_cached is None

    def test_post_tag_relationship(self, db, sample_user, sample_tags):
        """Test post-tag relationship."""
        post = Post(
            user_id=sample_user.id,
            title="Test",
            slug="test",
            body_markdown="Content",
            body_html="<p>Content</p>",
            tags=[sample_tags[0], sample_tags[1]],
        )
        db.session.add(post)
        db.session.commit()

        assert len(post.tags) == 2
        assert sample_tags[0] in post.tags
        assert sample_tags[1] in post.tags
        assert post in sample_tags[0].posts
        assert post in sample_tags[1].posts

    def test_post_tag_add_remove(self, db, sample_user, sample_tags):
        """Test adding/removing tags."""
        post = Post(
            user_id=sample_user.id,
            title="Test",
            slug="test",
            body_markdown="Content",
            body_html="<p>Content</p>",
            tags=[sample_tags[0]],
        )
        db.session.add(post)
        db.session.commit()

        assert len(post.tags) == 1

        # Add tag
        post.tags.append(sample_tags[1])
        db.session.commit()
        assert len(post.tags) == 2

        # Remove tag
        post.tags.remove(sample_tags[0])
        db.session.commit()
        assert len(post.tags) == 1
        assert sample_tags[1] in post.tags


@pytest.mark.unit
class TestTagModel:
    """Tests for Tag model."""

    def test_tag_creation(self, db):
        """Test tag creation."""
        tag = Tag(name="python", slug="python")
        db.session.add(tag)
        db.session.commit()

        assert tag.id is not None
        assert tag.name == "python"
        assert tag.slug == "python"

    def test_tag_name_uniqueness(self, db):
        """Test tag name uniqueness constraint."""
        tag1 = Tag(name="python", slug="python")
        db.session.add(tag1)
        db.session.commit()

        tag2 = Tag(name="python", slug="python-2")
        db.session.add(tag2)

        with pytest.raises(IntegrityError):
            db.session.commit()

    def test_tag_post_association(self, db, sample_user):
        """Test tag-post association."""
        tag = Tag(name="test-tag", slug="test-tag")
        db.session.add(tag)

        post1 = Post(
            user_id=sample_user.id,
            title="Post 1",
            slug="post-1",
            body_markdown="Content",
            body_html="<p>Content</p>",
            tags=[tag],
        )
        post2 = Post(
            user_id=sample_user.id,
            title="Post 2",
            slug="post-2",
            body_markdown="Content",
            body_html="<p>Content</p>",
            tags=[tag],
        )
        db.session.add(post1)
        db.session.add(post2)
        db.session.commit()

        assert len(tag.posts) == 2
        assert post1 in tag.posts
        assert post2 in tag.posts


@pytest.mark.unit
class TestSocialPostModel:
    """Tests for SocialPost model."""

    def test_social_post_creation(self, db, sample_post):
        """Test social post creation."""
        social_post = SocialPost(
            post_id=sample_post.id, platform="linkedin", content="LinkedIn content"
        )
        db.session.add(social_post)
        db.session.commit()

        assert social_post.id is not None
        assert social_post.post_id == sample_post.id
        assert social_post.platform == "linkedin"
        assert social_post.content == "LinkedIn content"
        assert social_post.created_at is not None
        assert social_post.updated_at is not None

    def test_social_post_platform_linkedin(self, db, sample_post):
        """Test LinkedIn social post."""
        social_post = SocialPost(
            post_id=sample_post.id,
            platform="linkedin",
            content="Professional LinkedIn post",
        )
        db.session.add(social_post)
        db.session.commit()

        assert social_post.platform == "linkedin"

    def test_social_post_platform_twitter(self, db, sample_post):
        """Test Twitter social post."""
        social_post = SocialPost(
            post_id=sample_post.id, platform="twitter", content="1/ Twitter thread"
        )
        db.session.add(social_post)
        db.session.commit()

        assert social_post.platform == "twitter"

    def test_social_post_relationship(self, db, sample_post):
        """Test social post relationship to blog post."""
        social_post = SocialPost(
            post_id=sample_post.id, platform="linkedin", content="Content"
        )
        db.session.add(social_post)
        db.session.commit()

        assert social_post.post == sample_post
        assert social_post in sample_post.social_posts

    def test_multiple_social_posts_per_post(self, db, sample_post):
        """Test multiple social posts for one blog post."""
        linkedin_post = SocialPost(
            post_id=sample_post.id, platform="linkedin", content="LinkedIn content"
        )
        twitter_post = SocialPost(
            post_id=sample_post.id, platform="twitter", content="Twitter content"
        )
        db.session.add(linkedin_post)
        db.session.add(twitter_post)
        db.session.commit()

        assert len(sample_post.social_posts) == 2
        assert linkedin_post in sample_post.social_posts
        assert twitter_post in sample_post.social_posts
