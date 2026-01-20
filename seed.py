"""Database seeding script.

Populates the database with realistic test data for development.
"""

import random
from datetime import datetime, timedelta, timezone

from app import create_app
from app.config import DevelopmentConfig
from app.extensions import db
from app.models import Post, SocialPost, Tag, User


def slugify(text):
    """Convert text to URL-friendly slug.

    Args:
        text: Text to convert

    Returns:
        str: Slug version of text
    """
    import re  # pylint: disable=import-outside-toplevel

    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[-\s]+", "-", text)
    return text


def generate_unique_slug(base_slug, model_class):
    """Generate a unique slug by appending numbers if needed.

    Args:
        base_slug: Base slug to start with
        model_class: Model class (Post or Tag)

    Returns:
        str: Unique slug
    """
    slug = base_slug
    counter = 1

    while model_class.query.filter_by(slug=slug).first():
        slug = f"{base_slug}-{counter}"
        counter += 1

    return slug


def create_users():
    """Create test users with fake Google OAuth data.

    Returns:
        list: List of created User objects
    """
    users_data = [
        {
            "google_sub": "1234567890abcdef",
            "email": "alice.developer@example.com",
            "name": "Alice Developer",
            "avatar_url": "https://i.pravatar.cc/150?img=1",
        },
        {
            "google_sub": "fedcba0987654321",
            "email": "bob.engineer@example.com",
            "name": "Bob Engineer",
            "avatar_url": "https://i.pravatar.cc/150?img=2",
        },
        {
            "google_sub": "abcd1234efgh5678",
            "email": "carol.designer@example.com",
            "name": "Carol Designer",
            "avatar_url": "https://i.pravatar.cc/150?img=3",
        },
    ]

    users = []
    for user_data in users_data:
        user = User(**user_data)
        db.session.add(user)
        users.append(user)

    db.session.commit()
    print(f"Created {len(users)} users")
    return users


def create_tags():
    """Create common blog tags.

    Returns:
        list: List of created Tag objects
    """
    tag_names = [
        "Python",
        "Flask",
        "Web Development",
        "Tutorial",
        "Best Practices",
        "API Design",
        "Database",
        "Testing",
        "DevOps",
        "Machine Learning",
    ]

    tags = []
    for name in tag_names:
        base_slug = slugify(name)
        unique_slug = generate_unique_slug(base_slug, Tag)
        tag = Tag(name=name, slug=unique_slug)
        db.session.add(tag)
        tags.append(tag)

    db.session.commit()
    print(f"Created {len(tags)} tags")
    return tags


def create_posts(users, tags):
    """Create blog posts with markdown content.

    Args:
        users: List of User objects
        tags: List of Tag objects

    Returns:
        list: List of created Post objects
    """
    posts_data = [
        {
            "title": "Getting Started with Flask",
            "body_markdown": """# Introduction to Flask

Flask is a lightweight WSGI web application framework in Python. It's designed to make getting started quick and easy, with the ability to scale up to complex applications.

## Why Flask?

- **Simple and flexible**: Flask provides the basics and lets you choose the rest
- **Well documented**: Extensive documentation and community support
- **Extensible**: Hundreds of extensions available

## Quick Example

```python
from flask import Flask

app = Flask(__name__)

@app.route('/')
def hello():
    return 'Hello, World!'
```

This is just the beginning of your Flask journey!""",
            "is_draft": False,
            "tag_names": ["Python", "Flask", "Tutorial"],
        },
        {
            "title": "Building RESTful APIs with Flask",
            "body_markdown": """# RESTful API Design

Creating a RESTful API with Flask is straightforward and powerful. Let's explore best practices.

## Key Principles

1. **Use HTTP methods correctly**: GET, POST, PUT, DELETE
2. **Return proper status codes**: 200, 201, 404, 500
3. **Version your API**: /api/v1/resource

## Example Endpoint

```python
@app.route('/api/v1/users', methods=['GET'])
def get_users():
    users = User.query.all()
    return jsonify([user.to_dict() for user in users])
```

Remember to validate input and handle errors gracefully!""",
            "is_draft": False,
            "tag_names": ["Flask", "API Design", "Best Practices"],
        },
        {
            "title": "Database Migrations in Flask",
            "body_markdown": """# Managing Database Changes

Database migrations are essential for maintaining schema consistency across environments.

## Using Flask-Migrate

Flask-Migrate is built on top of Alembic and integrates seamlessly with Flask-SQLAlchemy.

### Installation

```bash
pip install Flask-Migrate
```

### Basic Commands

- `flask db init` - Initialize migrations
- `flask db migrate` - Generate migration
- `flask db upgrade` - Apply migrations

Always review generated migrations before applying them to production!""",
            "is_draft": True,
            "tag_names": ["Flask", "Database", "Best Practices"],
        },
        {
            "title": "Testing Flask Applications",
            "body_markdown": """# Comprehensive Testing Guide

Testing is crucial for maintaining code quality and preventing regressions.

## Types of Tests

- **Unit tests**: Test individual functions
- **Integration tests**: Test component interactions
- **End-to-end tests**: Test complete user flows

## Example Test

```python
def test_home_page(client):
    response = client.get('/')
    assert response.status_code == 200
    assert b'Welcome' in response.data
```

Aim for high test coverage, but focus on critical paths first.""",
            "is_draft": False,
            "tag_names": ["Flask", "Testing", "Best Practices"],
        },
        {
            "title": "Deploying Flask to Production",
            "body_markdown": """# Production Deployment Checklist

Moving from development to production requires careful planning.

## Essential Steps

1. **Use a production WSGI server**: Gunicorn or uWSGI
2. **Enable HTTPS**: Use Let's Encrypt for free certificates
3. **Set up monitoring**: Track errors and performance
4. **Configure logging**: Centralized log management

## Environment Variables

Never hardcode secrets! Use environment variables:

```python
import os
SECRET_KEY = os.environ.get('SECRET_KEY')
```

Security should always be your top priority.""",
            "is_draft": False,
            "tag_names": ["Flask", "DevOps", "Best Practices"],
        },
        {
            "title": "Flask and Machine Learning Integration",
            "body_markdown": """# Serving ML Models with Flask

Flask makes it easy to deploy machine learning models as web services.

## Basic Architecture

1. Train your model
2. Save the model (pickle/joblib)
3. Load model in Flask app
4. Create prediction endpoint

## Example

```python
import pickle
from flask import request, jsonify

model = pickle.load(open('model.pkl', 'rb'))

@app.route('/predict', methods=['POST'])
def predict():
    data = request.get_json()
    prediction = model.predict([data['features']])
    return jsonify({'prediction': prediction.tolist()})
```

Consider using caching for frequently requested predictions.""",
            "is_draft": True,
            "tag_names": ["Flask", "Machine Learning", "API Design"],
        },
        {
            "title": "Advanced Flask Patterns",
            "body_markdown": """# Advanced Techniques

Once you've mastered the basics, explore these advanced patterns.

## Application Factory

The application factory pattern improves testability and modularity:

```python
def create_app(config_class):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    db.init_app(app)
    
    return app
```

## Blueprints

Organize large applications with blueprints:

```python
from flask import Blueprint

api_bp = Blueprint('api', __name__, url_prefix='/api')

@api_bp.route('/health')
def health():
    return {'status': 'healthy'}
```

These patterns scale well as your application grows.""",
            "is_draft": False,
            "tag_names": ["Flask", "Best Practices", "Web Development"],
        },
        {
            "title": "Flask Security Best Practices",
            "body_markdown": """# Securing Your Flask Application

Security should be built in from day one, not added as an afterthought.

## Essential Security Measures

### 1. CSRF Protection

```python
from flask_wtf.csrf import CSRFProtect

csrf = CSRFProtect(app)
```

### 2. Input Validation

Always validate and sanitize user input:

```python
from wtforms import StringField, validators

class UserForm(FlaskForm):
    email = StringField('Email', [validators.Email()])
```

### 3. SQL Injection Prevention

Use parameterized queries (SQLAlchemy does this automatically):

```python
# Good
User.query.filter_by(email=user_email).first()

# Bad - never do this!
# db.execute(f"SELECT * FROM user WHERE email = '{user_email}'")
```

### 4. XSS Protection

Jinja2 auto-escapes by default, but be careful with `|safe`:

```html
<!-- Safe -->
{{ user_input }}

<!-- Dangerous - only use with trusted content -->
{{ trusted_html|safe }}
```

## Additional Recommendations

- Use HTTPS everywhere
- Implement rate limiting
- Keep dependencies updated
- Use security headers (Flask-Talisman)
- Enable CORS carefully

Remember: security is an ongoing process, not a one-time task!""",
            "is_draft": False,
            "tag_names": ["Flask", "Best Practices", "Web Development"],
        },
    ]

    posts = []
    for i, post_data in enumerate(posts_data):
        # Assign posts to users in round-robin fashion
        user = users[i % len(users)]

        # Generate slug
        base_slug = slugify(post_data["title"])
        unique_slug = generate_unique_slug(base_slug, Post)

        # Convert markdown to HTML (simplified - using basic conversion)
        body_html = post_data["body_markdown"]

        # Get tags
        post_tags = [tag for tag in tags if tag.name in post_data["tag_names"]]

        # Create post with timestamp variation
        created_at = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(
            days=random.randint(1, 30)
        )

        post = Post(
            user_id=user.id,
            title=post_data["title"],
            slug=unique_slug,
            body_markdown=post_data["body_markdown"],
            body_html=body_html,
            is_draft=post_data["is_draft"],
            tags=post_tags,
            created_at=created_at,
            updated_at=created_at,
        )
        db.session.add(post)
        posts.append(post)

    db.session.commit()
    print(f"Created {len(posts)} posts")
    return posts


def create_social_posts(posts):
    """Create AI-generated social media posts.

    Args:
        posts: List of Post objects

    Returns:
        list: List of created SocialPost objects
    """
    linkedin_templates = [
        "🚀 Excited to share my latest blog post: {title}\n\n{summary}\n\n#Flask #Python #WebDev",
        "📝 New article alert: {title}\n\nKey takeaways:\n• {point1}\n• {point2}\n• {point3}\n\nRead more on my blog!",
        "💡 Just published: {title}\n\n{summary}\n\nWhat's your experience with this? Let me know in the comments!",
    ]

    twitter_templates = [
        "1/ 🧵 Thread: {title}\n\n{summary}",
        "1/ New blog post: {title}\n\n2/ {point1}\n\n3/ {point2}\n\n4/ Read the full article for more details!",
        "🔥 Just published: {title}\n\n{summary}\n\n#Flask #Python",
    ]

    social_posts = []

    # Create social posts for published posts only
    published_posts = [p for p in posts if not p.is_draft]

    for post in published_posts[:5]:  # Create for first 5 published posts
        # LinkedIn post
        linkedin_content = random.choice(linkedin_templates).format(
            title=post.title,
            summary="A comprehensive guide covering essential concepts and best practices.",
            point1="Clear explanations with code examples",
            point2="Production-ready patterns",
            point3="Security considerations",
        )

        linkedin_social = SocialPost(
            post_id=post.id,
            platform="linkedin",
            content=linkedin_content,
            created_at=post.created_at + timedelta(hours=2),
            updated_at=post.created_at + timedelta(hours=2),
        )
        db.session.add(linkedin_social)
        social_posts.append(linkedin_social)

        # Twitter post (for some posts)
        if random.random() > 0.3:  # 70% chance
            twitter_content = random.choice(twitter_templates).format(
                title=post.title,
                summary="Essential tips and tricks for developers.",
                point1="Start with the basics",
                point2="Follow best practices",
            )

            twitter_social = SocialPost(
                post_id=post.id,
                platform="twitter",
                content=twitter_content,
                created_at=post.created_at + timedelta(hours=3),
                updated_at=post.created_at + timedelta(hours=3),
            )
            db.session.add(twitter_social)
            social_posts.append(twitter_social)

    db.session.commit()
    print(f"Created {len(social_posts)} social posts")
    return social_posts


def seed_database():
    """Main seeding function.

    Populates the database with all test data.
    """
    app = create_app(DevelopmentConfig)

    with app.app_context():
        print("Starting database seeding...")

        # Drop all tables and recreate
        print("Dropping existing tables...")
        db.drop_all()

        print("Creating tables...")
        db.create_all()

        # Create data
        users = create_users()
        tags = create_tags()
        posts = create_posts(users, tags)
        social_posts = create_social_posts(posts)

        print("\n" + "=" * 50)
        print("Database seeding completed successfully!")
        print("=" * 50)
        print("\nSummary:")
        print(f"  - {len(users)} users created")
        print(f"  - {len(tags)} tags created")
        print(f"  - {len(posts)} posts created")
        print(f"    • {sum(1 for p in posts if p.is_draft)} drafts")
        print(f"    • {sum(1 for p in posts if not p.is_draft)} published")
        print(f"  - {len(social_posts)} social posts created")
        print("\nTest users:")
        for user in users:
            print(f"  - {user.name} ({user.email})")


if __name__ == "__main__":
    seed_database()
