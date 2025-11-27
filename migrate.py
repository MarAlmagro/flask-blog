"""Database migration script.

Creates or updates database schema to match current models.
"""

import re

from app import create_app
from app.config import DevelopmentConfig
from app.extensions import db


def slugify(text):
    """Convert text to slug.

    Args:
        text: The text to convert to a slug.

    Returns:
        A URL-safe slug string.
    """
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[-\s]+", "-", text)
    return text


def generate_unique_slug(model_class, base_slug, exclude_id=None):
    """Generate a unique slug for a model instance.

    Args:
        model_class: The model class (Post or Tag).
        base_slug: The base slug to start with.
        exclude_id: Optional ID to exclude from uniqueness check.

    Returns:
        A unique slug string.
    """
    slug = base_slug
    counter = 1
    while True:
        query = model_class.query.filter(model_class.slug == slug)
        if exclude_id:
            query = query.filter(model_class.id != exclude_id)
        if not query.first():
            break
        slug = f"{base_slug}-{counter}"
        counter += 1
    return slug


def add_slug_to_posts(inspector):
    """Add slug column to Post table and generate slugs.

    Args:
        inspector: SQLAlchemy inspector instance.
    """
    from app.models import Post  # pylint: disable=import-outside-toplevel
    from sqlalchemy import text  # pylint: disable=import-outside-toplevel

    columns = [col["name"] for col in inspector.get_columns("post")]
    if "slug" in columns:
        return

    print("Adding 'slug' column to 'post' table...")
    with db.engine.connect() as conn:
        conn.execute(text("ALTER TABLE post ADD COLUMN slug VARCHAR(255)"))
        conn.commit()
    print("Added 'slug' column to 'post' table.")

    # Generate slugs for existing posts
    print("Generating slugs for existing posts...")
    posts = Post.query.all()
    for post in posts:
        base_slug = slugify(post.title)
        post.slug = generate_unique_slug(Post, base_slug, post.id)

    db.session.commit()
    print(f"Generated slugs for {len(posts)} posts.")

    # Make slug unique
    with db.engine.connect() as conn:
        conn.execute(text("CREATE UNIQUE INDEX ix_post_slug ON post (slug)"))
        conn.commit()
    print("Added unique index to 'post.slug'.")


def add_slug_to_tags(inspector):
    """Add slug column to Tag table and generate slugs.

    Args:
        inspector: SQLAlchemy inspector instance.
    """
    from app.models import Tag  # pylint: disable=import-outside-toplevel
    from sqlalchemy import text  # pylint: disable=import-outside-toplevel

    columns = [col["name"] for col in inspector.get_columns("tag")]
    if "slug" in columns:
        return

    print("Adding 'slug' column to 'tag' table...")
    with db.engine.connect() as conn:
        conn.execute(text("ALTER TABLE tag ADD COLUMN slug VARCHAR(100)"))
        conn.commit()
    print("Added 'slug' column to 'tag' table.")

    # Generate slugs for existing tags
    print("Generating slugs for existing tags...")
    tags = Tag.query.all()
    for tag in tags:
        base_slug = slugify(tag.name)
        tag.slug = generate_unique_slug(Tag, base_slug, tag.id)

    db.session.commit()
    print(f"Generated slugs for {len(tags)} tags.")

    # Make slug unique
    with db.engine.connect() as conn:
        conn.execute(text("CREATE UNIQUE INDEX ix_tag_slug ON tag (slug)"))
        conn.commit()
    print("Added unique index to 'tag.slug'.")


def create_social_post_table(existing_tables):
    """Create SocialPost table if it doesn't exist.

    Args:
        existing_tables: List of existing table names.
    """
    from app.models import SocialPost  # pylint: disable=import-outside-toplevel

    if "social_post" in existing_tables:
        return

    print("Creating 'social_post' table...")
    SocialPost.__table__.create(db.engine)
    print("Created 'social_post' table.")


def add_ai_cache_to_posts(inspector):
    """Add AI cache columns to Post table.

    Args:
        inspector: SQLAlchemy inspector instance.
    """
    from sqlalchemy import text  # pylint: disable=import-outside-toplevel

    columns = [col["name"] for col in inspector.get_columns("post")]

    if "summary_cached" not in columns:
        print("Adding 'summary_cached' column to 'post' table...")
        with db.engine.connect() as conn:
            conn.execute(text("ALTER TABLE post ADD COLUMN summary_cached TEXT"))
            conn.commit()
        print("Added 'summary_cached' column to 'post' table.")

    if "ai_tags_cached" not in columns:
        print("Adding 'ai_tags_cached' column to 'post' table...")
        with db.engine.connect() as conn:
            conn.execute(
                text("ALTER TABLE post ADD COLUMN ai_tags_cached VARCHAR(500)")
            )
            conn.commit()
        print("Added 'ai_tags_cached' column to 'post' table.")


def migrate_database():
    """Create or update database schema.

    This script handles adding new columns to existing tables
    and creating new tables as needed.
    """
    app = create_app(DevelopmentConfig)

    with app.app_context():
        # Import models to ensure they're registered
        # pylint: disable=import-outside-toplevel,unused-import
        from app.models import Post, Tag, User, SocialPost
        from sqlalchemy import inspect

        inspector = inspect(db.engine)
        existing_tables = inspector.get_table_names()

        if not existing_tables:
            print("Creating all tables from scratch...")
            db.create_all()
            print("All tables created successfully.")
        else:
            print("Database exists. Checking for new columns...")

            if "post" in existing_tables:
                add_slug_to_posts(inspector)
                add_ai_cache_to_posts(inspector)

            if "tag" in existing_tables:
                add_slug_to_tags(inspector)

            create_social_post_table(existing_tables)

            print("Migration completed successfully.")


if __name__ == "__main__":
    migrate_database()
