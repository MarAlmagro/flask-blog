"""Tests for posts blueprint routes.

Tests CRUD operations, access control, and helper functions.
"""

import pytest

from app.models import Post, Tag
from app.posts.routes import (
    generate_unique_slug,
    markdown_to_html,
    parse_tags,
    slugify,
)


@pytest.mark.unit
class TestListPosts:
    """Tests for list posts route."""

    def test_list_posts_requires_authentication(self, client):
        """Test list posts requires authentication."""
        response = client.get("/posts/")

        assert response.status_code == 302
        assert "login" in response.location

    def test_list_posts_shows_user_posts_only(
        self, client, db, sample_user, sample_user_2
    ):
        """Test list posts shows user's posts only."""
        # Create posts for both users
        post1 = Post(
            user_id=sample_user.id,
            title="User 1 Post",
            slug="user-1-post",
            body_markdown="Content",
            body_html="<p>Content</p>",
        )
        post2 = Post(
            user_id=sample_user_2.id,
            title="User 2 Post",
            slug="user-2-post",
            body_markdown="Content",
            body_html="<p>Content</p>",
        )
        db.session.add(post1)
        db.session.add(post2)
        db.session.commit()

        with client:
            # Log in as user 1
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            response = client.get("/posts/")

            assert response.status_code == 200
            assert b"User 1 Post" in response.data
            assert b"User 2 Post" not in response.data

    def test_list_posts_shows_drafts_and_published(self, client, db, sample_user):
        """Test list posts shows both drafts and published."""
        draft = Post(
            user_id=sample_user.id,
            title="Draft Post",
            slug="draft-post",
            body_markdown="Draft",
            body_html="<p>Draft</p>",
            is_draft=True,
        )
        published = Post(
            user_id=sample_user.id,
            title="Published Post",
            slug="published-post",
            body_markdown="Published",
            body_html="<p>Published</p>",
            is_draft=False,
        )
        db.session.add(draft)
        db.session.add(published)
        db.session.commit()

        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            response = client.get("/posts/")

            assert response.status_code == 200
            assert b"Draft Post" in response.data
            assert b"Published Post" in response.data

    def test_list_posts_ordered_by_creation_date(self, client, db, sample_user):
        """Test list posts ordered by creation date (newest first)."""
        # Create posts (they'll have sequential timestamps)
        post1 = Post(
            user_id=sample_user.id,
            title="First Post",
            slug="first-post",
            body_markdown="Content",
            body_html="<p>Content</p>",
        )
        post2 = Post(
            user_id=sample_user.id,
            title="Second Post",
            slug="second-post",
            body_markdown="Content",
            body_html="<p>Content</p>",
        )
        db.session.add(post1)
        db.session.commit()
        db.session.add(post2)
        db.session.commit()

        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            response = client.get("/posts/")

            # Second post should appear before first post in HTML
            data = response.data.decode()
            second_pos = data.find("Second Post")
            first_pos = data.find("First Post")
            assert second_pos < first_pos


@pytest.mark.unit
class TestCreatePost:
    """Tests for create post route."""

    def test_new_post_form_requires_authentication(self, client):
        """Test new post form requires authentication."""
        response = client.get("/posts/new")

        assert response.status_code == 302
        assert "login" in response.location

    def test_new_post_form_renders(self, client, sample_user):
        """Test new post form renders correctly."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            response = client.get("/posts/new")

            assert response.status_code == 200
            assert b"title" in response.data.lower()
            assert b"body" in response.data.lower()

    def test_create_post_with_valid_data(
        self, client, sample_user
    ):  # pylint: disable=unused-argument
        """Test create post with valid data."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            response = client.post(
                "/posts/new",
                data={
                    "title": "New Test Post",
                    "body": "# Heading\n\nContent here",
                    "tags": "python, flask",
                },
                follow_redirects=False,
            )

            assert response.status_code == 302

            post = Post.query.filter_by(title="New Test Post").first()
            assert post is not None
            assert post.slug == "new-test-post"
            assert post.body_markdown == "# Heading\n\nContent here"
            assert "<h1>Heading</h1>" in post.body_html
            assert len(post.tags) == 2

    def test_create_post_as_draft(
        self, client, sample_user
    ):  # pylint: disable=unused-argument
        """Test create post as draft."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            client.post(
                "/posts/new",
                data={
                    "title": "Draft Post",
                    "body": "Draft content",
                    "is_draft": "on",
                },
            )

            post = Post.query.filter_by(title="Draft Post").first()
            assert post.is_draft is True

    def test_create_post_as_published(
        self, client, sample_user
    ):  # pylint: disable=unused-argument
        """Test create post as published."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            client.post(
                "/posts/new",
                data={
                    "title": "Published Post",
                    "body": "Published content",
                    # is_draft not checked
                },
            )

            post = Post.query.filter_by(title="Published Post").first()
            assert post.is_draft is False

    def test_create_post_without_title(self, client, sample_user):
        """Test create post without title shows error."""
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

    def test_create_post_without_body(self, client, sample_user):
        """Test create post without body shows error."""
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

    def test_create_post_with_tags(
        self, client, sample_user
    ):  # pylint: disable=unused-argument
        """Test create post with tags."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            client.post(
                "/posts/new",
                data={
                    "title": "Tagged Post",
                    "body": "Content",
                    "tags": "python, flask, web",
                },
            )

            post = Post.query.filter_by(title="Tagged Post").first()
            assert len(post.tags) == 3
            tag_names = [tag.name for tag in post.tags]
            assert "python" in tag_names
            assert "flask" in tag_names
            assert "web" in tag_names

    def test_create_post_generates_unique_slug(
        self, client, sample_user
    ):  # pylint: disable=unused-argument
        """Test create post generates unique slug."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            # Create first post
            client.post(
                "/posts/new",
                data={
                    "title": "Test Post",
                    "body": "Content 1",
                },
            )

            # Create second post with same title
            client.post(
                "/posts/new",
                data={
                    "title": "Test Post",
                    "body": "Content 2",
                },
            )

            posts = Post.query.filter(Post.title == "Test Post").all()
            assert len(posts) == 2
            assert posts[0].slug == "test-post"
            assert posts[1].slug == "test-post-1"


@pytest.mark.unit
class TestViewPost:
    """Tests for view post routes."""

    def test_view_published_post_unauthenticated(self, client, sample_post):
        """Test view published post without authentication."""
        response = client.get(f"/posts/{sample_post.id}")

        assert response.status_code == 200
        assert sample_post.title.encode() in response.data

    def test_view_published_post_authenticated(self, client, sample_post, sample_user):
        """Test view published post with authentication."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            response = client.get(f"/posts/{sample_post.id}")

            assert response.status_code == 200
            assert sample_post.title.encode() in response.data

    def test_view_draft_post_as_author(self, client, sample_draft_post, sample_user):
        """Test view draft post as author."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            response = client.get(f"/posts/{sample_draft_post.id}")

            assert response.status_code == 200
            assert sample_draft_post.title.encode() in response.data

    def test_view_draft_post_as_different_user(
        self, client, db, sample_user, sample_user_2
    ):
        """Test view draft post as different user returns 403."""
        draft = Post(
            user_id=sample_user.id,
            title="Private Draft",
            slug="private-draft",
            body_markdown="Private",
            body_html="<p>Private</p>",
            is_draft=True,
        )
        db.session.add(draft)
        db.session.commit()

        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user_2.id)

            response = client.get(f"/posts/{draft.id}")

            assert response.status_code == 403

    def test_view_draft_post_unauthenticated(self, client, sample_draft_post):
        """Test view draft post without authentication returns 403."""
        response = client.get(f"/posts/{sample_draft_post.id}")

        assert response.status_code == 403

    def test_view_nonexistent_post(self, client):
        """Test view non-existent post returns 404."""
        response = client.get("/posts/99999")

        assert response.status_code == 404

    def test_view_post_by_slug_published(self, client, sample_post):
        """Test view post by slug (published)."""
        response = client.get(f"/posts/{sample_post.slug}")

        assert response.status_code == 200
        assert sample_post.title.encode() in response.data

    def test_view_post_by_slug_draft_as_author(
        self, client, sample_draft_post, sample_user
    ):
        """Test view post by slug (draft, as author)."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            response = client.get(f"/posts/{sample_draft_post.slug}")

            assert response.status_code == 200

    def test_view_post_by_slug_draft_unauthorized(self, client, sample_draft_post):
        """Test view post by slug (draft, unauthorized) returns 403."""
        response = client.get(f"/posts/{sample_draft_post.slug}")

        assert response.status_code == 403

    def test_view_post_by_nonexistent_slug(self, client):
        """Test view post by non-existent slug returns 404."""
        response = client.get("/posts/nonexistent-slug-12345")

        assert response.status_code == 404


@pytest.mark.unit
class TestEditPost:
    """Tests for edit post route."""

    def test_edit_post_form_requires_authentication(self, client, sample_post):
        """Test edit post form requires authentication."""
        response = client.get(f"/posts/{sample_post.id}/edit")

        assert response.status_code == 302
        assert "login" in response.location

    def test_edit_post_form_requires_ownership(
        self, client, db, sample_user, sample_user_2
    ):
        """Test edit post form requires ownership."""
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

            response = client.get(f"/posts/{post.id}/edit")

            assert response.status_code == 403

    def test_edit_post_form_renders_with_existing_data(
        self, client, db, sample_user, sample_tags
    ):
        """Test edit post form renders with existing data."""
        post = Post(
            user_id=sample_user.id,
            title="Edit Test",
            slug="edit-test",
            body_markdown="# Content",
            body_html="<h1>Content</h1>",
            tags=[sample_tags[0], sample_tags[1]],
        )
        db.session.add(post)
        db.session.commit()

        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            response = client.get(f"/posts/{post.id}/edit")

            assert response.status_code == 200
            assert b"Edit Test" in response.data
            assert b"# Content" in response.data
            assert sample_tags[0].name.encode() in response.data

    def test_update_post_with_valid_data(self, client, db, sample_post, sample_user):
        """Test update post with valid data."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            client.post(
                f"/posts/{sample_post.id}/edit",
                data={
                    "title": "Updated Title",
                    "body": "# Updated Content",
                },
            )

            # Verify update was successful

            db.session.refresh(sample_post)
            assert sample_post.title == "Updated Title"
            assert sample_post.body_markdown == "# Updated Content"
            assert "<h1>Updated Content</h1>" in sample_post.body_html

    def test_update_post_invalidates_ai_cache(self, client, db, sample_user):
        """Test update post invalidates AI cache."""
        post = Post(
            user_id=sample_user.id,
            title="Cached Post",
            slug="cached-post",
            body_markdown="Content",
            body_html="<p>Content</p>",
            summary_cached="Cached summary",
            ai_tags_cached="tag1, tag2",
        )
        db.session.add(post)
        db.session.commit()

        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            client.post(
                f"/posts/{post.id}/edit",
                data={
                    "title": "Updated",
                    "body": "Updated content",
                },
            )

            db.session.refresh(post)
            assert post.summary_cached is None
            assert post.ai_tags_cached is None

    def test_update_post_changes_draft_status(self, client, db, sample_draft_post, sample_user):
        """Test update post changes draft status."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            client.post(
                f"/posts/{sample_draft_post.id}/edit",
                data={
                    "title": sample_draft_post.title,
                    "body": sample_draft_post.body_markdown,
                    # is_draft not checked
                },
            )

            db.session.refresh(sample_draft_post)
            assert sample_draft_post.is_draft is False

    def test_update_post_without_title(self, client, sample_post, sample_user):
        """Test update post without title shows error."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            response = client.post(
                f"/posts/{sample_post.id}/edit",
                data={
                    "title": "",
                    "body": "Content",
                },
            )

            assert response.status_code == 200
            assert b"required" in response.data.lower()

    def test_update_post_without_body(self, client, sample_post, sample_user):
        """Test update post without body shows error."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            response = client.post(
                f"/posts/{sample_post.id}/edit",
                data={
                    "title": "Title",
                    "body": "",
                },
            )

            assert response.status_code == 200
            assert b"required" in response.data.lower()

    def test_update_post_tags(self, client, db, sample_user, sample_tags):
        """Test update post tags."""
        post = Post(
            user_id=sample_user.id,
            title="Tagged Post",
            slug="tagged-post",
            body_markdown="Content",
            body_html="<p>Content</p>",
            tags=[sample_tags[0], sample_tags[1]],
        )
        db.session.add(post)
        db.session.commit()

        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            client.post(
                f"/posts/{post.id}/edit",
                data={
                    "title": "Tagged Post",
                    "body": "Content",
                    "tags": "django, web",
                },
            )

            db.session.refresh(post)
            tag_names = [tag.name for tag in post.tags]
            assert "django" in tag_names
            assert "web" in tag_names
            assert "python" not in tag_names


@pytest.mark.unit
class TestDeletePost:
    """Tests for delete post route."""

    def test_delete_post_requires_authentication(self, client, sample_post):
        """Test delete post requires authentication."""
        response = client.post(f"/posts/{sample_post.id}/delete")

        assert response.status_code == 302
        assert "login" in response.location

    def test_delete_post_requires_ownership(
        self, client, db, sample_user, sample_user_2
    ):
        """Test delete post requires ownership."""
        post = Post(
            user_id=sample_user.id,
            title="User 1 Post",
            slug="user-1-post",
            body_markdown="Content",
            body_html="<p>Content</p>",
        )
        db.session.add(post)
        db.session.commit()
        post_id = post.id

        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user_2.id)

            response = client.post(f"/posts/{post_id}/delete")

            assert response.status_code == 403
            # Verify post was not deleted
            assert Post.query.get(post_id) is not None

    def test_delete_post_as_owner(
        self, client, sample_post, sample_user
    ):  # pylint: disable=unused-argument
        """Test delete post as owner."""
        post_id = sample_post.id

        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            response = client.post(f"/posts/{post_id}/delete")

            assert response.status_code == 302
            assert response.location.endswith("/posts/")

            # Verify post was deleted
            assert Post.query.get(post_id) is None

    def test_delete_nonexistent_post(self, client, sample_user):
        """Test delete non-existent post returns 404."""
        with client:
            with client.session_transaction() as sess:
                sess["_user_id"] = str(sample_user.id)

            response = client.post("/posts/99999/delete")

            assert response.status_code == 404


@pytest.mark.unit
class TestHelperFunctions:
    """Tests for helper functions."""

    def test_slugify_basic(self):
        """Test slugify function with basic input."""
        assert slugify("Hello World!") == "hello-world"

    def test_slugify_multiple_spaces(self):
        """Test slugify with multiple spaces."""
        assert slugify("  Multiple   Spaces  ") == "multiple-spaces"

    def test_slugify_special_characters(self):
        """Test slugify with special characters."""
        assert slugify("Special@#$Characters") == "specialcharacters"

    def test_generate_unique_slug_no_conflict(
        self, db
    ):  # pylint: disable=unused-argument
        """Test generate_unique_slug with no conflict."""
        slug = generate_unique_slug("unique-slug", Post)
        assert slug == "unique-slug"

    def test_generate_unique_slug_with_conflict(
        self, sample_post
    ):  # pylint: disable=unused-argument
        """Test generate_unique_slug with existing slug."""
        slug = generate_unique_slug("test-post", Post)
        assert slug == "test-post-1"

    def test_generate_unique_slug_multiple_conflicts(
        self, db, sample_user
    ):  # pylint: disable=unused-argument
        """Test generate_unique_slug with multiple conflicts."""
        post1 = Post(
            user_id=sample_user.id,
            title="Test",
            slug="test",
            body_markdown="Content",
            body_html="<p>Content</p>",
        )
        post2 = Post(
            user_id=sample_user.id,
            title="Test",
            slug="test-1",
            body_markdown="Content",
            body_html="<p>Content</p>",
        )
        db.session.add(post1)
        db.session.add(post2)
        db.session.commit()

        slug = generate_unique_slug("test", Post)
        assert slug == "test-2"

    def test_markdown_to_html_heading(self):
        """Test markdown_to_html with heading."""
        html = markdown_to_html("# Heading")
        assert "<h1>Heading</h1>" in html

    def test_markdown_to_html_fenced_code(self):
        """Test markdown_to_html with fenced code blocks."""
        markdown_text = "```python\nprint('hello')\n```"
        html = markdown_to_html(markdown_text)
        assert "<code>" in html or "python" in html

    def test_markdown_to_html_tables(self):
        """Test markdown_to_html with tables."""
        markdown_text = "| Col1 | Col2 |\n|------|------|\n| A | B |"
        html = markdown_to_html(markdown_text)
        assert "<table>" in html

    def test_parse_tags_basic(self, db):  # pylint: disable=unused-argument
        """Test parse_tags with basic input."""
        tags = parse_tags("python, flask, web")
        assert len(tags) == 3
        assert tags[0].name == "python"
        assert tags[1].name == "flask"
        assert tags[2].name == "web"

    def test_parse_tags_creates_new_tags(self, db):  # pylint: disable=unused-argument
        """Test parse_tags creates tags if they don't exist."""
        parse_tags("newtag1, newtag2")
        db.session.commit()

        assert Tag.query.filter_by(name="newtag1").first() is not None
        assert Tag.query.filter_by(name="newtag2").first() is not None

    def test_parse_tags_reuses_existing_tags(
        self, sample_tags
    ):  # pylint: disable=unused-argument
        """Test parse_tags reuses existing tags."""
        initial_count = Tag.query.count()
        tags = parse_tags("python, flask")

        assert len(tags) == 2
        assert Tag.query.count() == initial_count

    def test_parse_tags_strips_whitespace(
        self, db
    ):  # pylint: disable=unused-argument
        """Test parse_tags strips whitespace."""
        tags = parse_tags("  python  ,  flask  ")
        assert tags[0].name == "python"
        assert tags[1].name == "flask"

    def test_parse_tags_empty_string(self, db):  # pylint: disable=unused-argument
        """Test parse_tags with empty string."""
        tags = parse_tags("")
        assert not tags

    def test_parse_tags_none(self, db):  # pylint: disable=unused-argument
        """Test parse_tags with None."""
        tags = parse_tags(None)
        assert not tags
