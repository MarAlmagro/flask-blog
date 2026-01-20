# pylint: disable=too-few-public-methods

"""Database models module.

Defines all database models: User, Post, Tag, and their relationships.
"""

from datetime import datetime, timezone

from app.extensions import db


# Association table for Post-Tag many-to-many relationship
post_tags = db.Table(
    "post_tags",
    db.Column("post_id", db.Integer, db.ForeignKey("post.id"), primary_key=True),
    db.Column("tag_id", db.Integer, db.ForeignKey("tag.id"), primary_key=True),
)


class User(db.Model):
    """User model representing authenticated users.

    Attributes:
        id: Primary key
        google_sub: Google OAuth subject identifier (unique)
        email: User email address
        name: User display name
        avatar_url: URL to user's avatar image
        created_at: Timestamp when user was created
        updated_at: Timestamp when user was last updated
        posts: Relationship to Post objects
    """

    __tablename__ = "user"

    id = db.Column(db.Integer, primary_key=True)
    google_sub = db.Column(db.String(255), unique=True, nullable=False, index=True)
    email = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(255), nullable=False)
    avatar_url = db.Column(db.String(512))
    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
        nullable=False,
    )
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
        onupdate=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
        nullable=False,
    )

    posts = db.relationship("Post", backref="author", lazy=True)

    def get_id(self):
        """Return user ID for Flask-Login.

        Returns:
            str: User ID as string
        """
        return str(self.id)

    def is_authenticated(self):
        """Check if user is authenticated.

        Returns:
            bool: Always True for authenticated users
        """
        return True

    def is_active(self):
        """Check if user account is active.

        Returns:
            bool: Always True for active users
        """
        return True

    def is_anonymous(self):
        """Check if user is anonymous.

        Returns:
            bool: Always False for authenticated users
        """
        return False


class Post(db.Model):
    """Post model representing blog posts.

    Attributes:
        id: Primary key
        user_id: Foreign key to User
        title: Post title
        slug: URL-friendly version of title
        body_markdown: Post content in Markdown format
        body_html: Post content converted to HTML
        is_draft: Whether post is a draft or published
        summary_cached: Cached AI-generated summary
        ai_tags_cached: Cached AI-generated tags (comma-separated)
        created_at: Timestamp when post was created
        updated_at: Timestamp when post was last updated
        tags: Relationship to Tag objects through association table
    """

    __tablename__ = "post"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    slug = db.Column(db.String(255), unique=True, nullable=False, index=True)
    body_markdown = db.Column(db.Text, nullable=False)
    body_html = db.Column(db.Text, nullable=False)
    is_draft = db.Column(db.Boolean, default=True, nullable=False)
    summary_cached = db.Column(db.Text, nullable=True)
    ai_tags_cached = db.Column(db.String(500), nullable=True)
    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
        nullable=False,
    )
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
        onupdate=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
        nullable=False,
    )

    tags = db.relationship(
        "Tag",
        secondary=post_tags,
        lazy="subquery",
        backref=db.backref("posts", lazy=True),
    )


class Tag(db.Model):
    """Tag model for categorizing posts.

    Attributes:
        id: Primary key
        name: Tag name (unique)
        slug: URL-friendly version of name
    """

    __tablename__ = "tag"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False, index=True)
    slug = db.Column(db.String(100), unique=True, nullable=False, index=True)


class SocialPost(db.Model):
    """SocialPost model for storing AI-generated social media content.

    Attributes:
        id: Primary key
        post_id: Foreign key to Post
        platform: Social media platform (linkedin or twitter)
        content: Generated content for the platform
        created_at: Timestamp when social post was created
        updated_at: Timestamp when social post was last updated
        post: Relationship to Post object
    """

    __tablename__ = "social_post"

    id = db.Column(db.Integer, primary_key=True)
    post_id = db.Column(db.Integer, db.ForeignKey("post.id"), nullable=False)
    platform = db.Column(db.String(50), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
        nullable=False,
    )
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
        onupdate=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
        nullable=False,
    )

    post = db.relationship("Post", backref=db.backref("social_posts", lazy=True))


class RateLimit(db.Model):
    """RateLimit model for persistent API rate limiting.

    Attributes:
        id: Primary key
        user_id: Foreign key to User
        endpoint: API endpoint being rate limited
        request_count: Number of requests in current window
        window_start: Start time of current rate limit window
        window_duration: Duration of rate limit window in seconds
    """

    __tablename__ = "rate_limit"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    endpoint = db.Column(db.String(100), nullable=False)
    request_count = db.Column(db.Integer, default=0, nullable=False)
    window_start = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
        nullable=False,
    )
    window_duration = db.Column(
        db.Integer, default=3600, nullable=False
    )  # 1 hour default

    # Composite index for efficient lookups
    __table_args__ = (db.Index("idx_user_endpoint", "user_id", "endpoint"),)

    user = db.relationship("User", backref=db.backref("rate_limits", lazy=True))
