"""Database migration script.

Creates or updates database schema to match current models.
"""

import os

from app import create_app
from app.config import DevelopmentConfig
from app.extensions import db


def migrate_database():
    """Create or update database schema.

    This script handles adding new columns to existing tables
    and creating new tables as needed.
    """
    app = create_app(DevelopmentConfig)

    with app.app_context():
        # Import models to ensure they're registered
        from app.models import Post, Tag, User, SocialPost  # pylint: disable=import-outside-toplevel,unused-import

        # Get database inspector
        from sqlalchemy import inspect, text  # pylint: disable=import-outside-toplevel

        inspector = inspect(db.engine)

        # Check if tables exist
        existing_tables = inspector.get_table_names()

        if not existing_tables:
            print("Creating all tables from scratch...")
            db.create_all()
            print("All tables created successfully.")
        else:
            print("Database exists. Checking for new columns...")

            # Check Post table for slug column
            if 'post' in existing_tables:
                columns = [col['name'] for col in inspector.get_columns('post')]
                if 'slug' not in columns:
                    print("Adding 'slug' column to 'post' table...")
                    with db.engine.connect() as conn:
                        conn.execute(text(
                            "ALTER TABLE post ADD COLUMN slug VARCHAR(255)"
                        ))
                        conn.commit()
                    print("Added 'slug' column to 'post' table.")

                    # Generate slugs for existing posts
                    print("Generating slugs for existing posts...")
                    import re  # pylint: disable=import-outside-toplevel

                    def slugify(text):
                        """Convert text to slug."""
                        text = text.lower().strip()
                        text = re.sub(r'[^\w\s-]', '', text)
                        text = re.sub(r'[-\s]+', '-', text)
                        return text

                    posts = Post.query.all()
                    for post in posts:
                        base_slug = slugify(post.title)
                        slug = base_slug
                        counter = 1
                        while Post.query.filter(
                            Post.slug == slug, Post.id != post.id
                        ).first():
                            slug = f"{base_slug}-{counter}"
                            counter += 1
                        post.slug = slug

                    db.session.commit()
                    print(f"Generated slugs for {len(posts)} posts.")

                    # Make slug unique and not nullable
                    with db.engine.connect() as conn:
                        conn.execute(text(
                            "CREATE UNIQUE INDEX ix_post_slug ON post (slug)"
                        ))
                        conn.commit()
                    print("Added unique index to 'post.slug'.")

            # Check Tag table for slug column
            if 'tag' in existing_tables:
                columns = [col['name'] for col in inspector.get_columns('tag')]
                if 'slug' not in columns:
                    print("Adding 'slug' column to 'tag' table...")
                    with db.engine.connect() as conn:
                        conn.execute(text(
                            "ALTER TABLE tag ADD COLUMN slug VARCHAR(100)"
                        ))
                        conn.commit()
                    print("Added 'slug' column to 'tag' table.")

                    # Generate slugs for existing tags
                    print("Generating slugs for existing tags...")
                    import re  # pylint: disable=import-outside-toplevel,redefined-outer-name

                    def slugify(text):
                        """Convert text to slug."""
                        text = text.lower().strip()
                        text = re.sub(r'[^\w\s-]', '', text)
                        text = re.sub(r'[-\s]+', '-', text)
                        return text

                    tags = Tag.query.all()
                    for tag in tags:
                        base_slug = slugify(tag.name)
                        slug = base_slug
                        counter = 1
                        while Tag.query.filter(
                            Tag.slug == slug, Tag.id != tag.id
                        ).first():
                            slug = f"{base_slug}-{counter}"
                            counter += 1
                        tag.slug = slug

                    db.session.commit()
                    print(f"Generated slugs for {len(tags)} tags.")

                    # Make slug unique and not nullable
                    with db.engine.connect() as conn:
                        conn.execute(text(
                            "CREATE UNIQUE INDEX ix_tag_slug ON tag (slug)"
                        ))
                        conn.commit()
                    print("Added unique index to 'tag.slug'.")

            # Check if SocialPost table exists
            if 'social_post' not in existing_tables:
                print("Creating 'social_post' table...")
                # Create just the SocialPost table
                SocialPost.__table__.create(db.engine)
                print("Created 'social_post' table.")

            print("Migration completed successfully.")


if __name__ == '__main__':
    migrate_database()

