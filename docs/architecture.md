# Project Architecture

[← Back to README](../README.md)

---

## Table of Contents

- [Overview](#overview)
- [Design Patterns](#design-patterns)
- [Application Factory](#application-factory)
- [Blueprints](#blueprints)
- [Data Models](#data-models)
- [Flask Extensions](#flask-extensions)
- [Configuration System](#configuration-system)
- [Authentication Flow](#authentication-flow)
- [AI Architecture](#ai-architecture)
- [Error Handling](#error-handling)
- [Logging](#logging)
- [Technical Decisions](#technical-decisions)

---

## Overview

FlaskBlog follows a modular architecture based on Flask's **Application Factory Pattern** and **Blueprints**. The application is designed to be testable, extensible, and maintainable.

```
                    ┌─────────────────┐
                    │   run.py        │  Entry point
                    └────────┬────────┘
                             │
                    ┌────────▼────────┐
                    │  create_app()   │  Application Factory
                    │  app/__init__.py│
                    └────────┬────────┘
                             │
              ┌──────────────┼──────────────┐
              │              │              │
     ┌────────▼──────┐ ┌────▼────┐ ┌──────▼──────┐
     │  Extensions   │ │ Config  │ │  Blueprints │
     │  extensions.py│ │config.py│ │             │
     └───────────────┘ └─────────┘ └──────┬──────┘
                                          │
                          ┌───────────────┼───────────────┐───────────┐
                          │               │               │           │
                   ┌──────▼──┐    ┌───────▼──┐    ┌──────▼──┐ ┌─────▼───┐
                   │  auth/  │    │  posts/  │    │   ai/   │ │  main/  │
                   │ OAuth   │    │  CRUD    │    │  AI API │ │  Home   │
                   └─────────┘    └──────────┘    └─────────┘ └─────────┘
                                          │               │
                                   ┌──────▼───────────────▼──────┐
                                   │        models.py            │
                                   │  User, Post, Tag,           │
                                   │  SocialPost, RateLimit      │
                                   └──────────────┬──────────────┘
                                                  │
                                           ┌──────▼──────┐
                                           │  SQLAlchemy │
                                           │  (SQLite /  │
                                           │  PostgreSQL)│
                                           └─────────────┘
```

---

## Design Patterns

### Application Factory

The Application Factory pattern (`create_app()`) enables:

- **Multiple instances** of the application with different configurations
- **Easy testing**: each test creates its own instance with `UnitTestConfig`
- **Lazy initialization**: extensions are initialized inside the factory, not at import time

```python
# app/__init__.py
def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    # Initialize extensions, register blueprints...
    return app
```

### Blueprints

Each functional module is an independent **Blueprint** with its own URL namespace:

| Blueprint | Prefix | Responsibility |
|-----------|--------|---------------|
| `auth_bp` | `/auth` | OAuth authentication |
| `posts_bp` | `/posts` | Post CRUD |
| `ai_bp` | `/ai` | AI API (JSON) |
| `main_bp` | `/` | Main pages |

### Centralized Extensions

Extensions are instantiated in `extensions.py` (without binding to the app) and initialized in the factory. This avoids **circular imports**:

```python
# extensions.py — Instantiation
db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
# ...

# __init__.py — Initialization in factory
db.init_app(app)
migrate.init_app(app, db)
login_manager.init_app(app)
```

---

## Blueprints

### auth/ — Authentication

- **Login**: Redirects to Google OAuth, receives callback with user data
- **Auto-registration**: If the user doesn't exist, they are created on first login
- **Logout**: Closes the Flask-Login session

### posts/ — Post Management

- **Full CRUD**: Create, read, edit posts
- **Markdown**: Converts Markdown content to HTML on save
- **Slugs**: Generates friendly URLs from the title (with deduplication)
- **Tags**: Tag management with many-to-many relationship
- **Drafts**: Publishing system with draft/published status

### ai/ — AI API

- **JSON endpoints**: REST API without CSRF (explicitly exempt)
- **Dual providers**: OpenAI (primary) + Gemini (fallback)
- **Caching**: Summary and tag results are cached in the Post model
- **Social persistence**: LinkedIn/Twitter content is saved in SocialPost
- **Rate limiting**: Persistent per-user/endpoint usage control

### main/ — Main Pages

- **Home page**: Listing of published posts

---

## Data Models

### Relationship Diagram

```
┌──────────────┐       ┌──────────────┐       ┌──────────────┐
│     User     │       │     Post     │       │     Tag      │
├──────────────┤       ├──────────────┤       ├──────────────┤
│ id (PK)      │──1:N──│ id (PK)      │──N:M──│ id (PK)      │
│ google_sub   │       │ user_id (FK) │       │ name         │
│ email        │       │ title        │       │ slug         │
│ name         │       │ slug         │       └──────────────┘
│ avatar_url   │       │ body_markdown│              ▲
│ created_at   │       │ body_html    │              │
│ updated_at   │       │ is_draft     │        post_tags
└──────────────┘       │ summary_cached    (association table)
       │               │ ai_tags_cached│
       │               │ created_at   │
       │               │ updated_at   │
       │               └──────┬───────┘
       │                      │
       │               ┌──────▼───────┐
       │               │  SocialPost  │
       │               ├──────────────┤
       │               │ id (PK)      │
       │               │ post_id (FK) │
       │               │ platform     │
       │               │ content      │
       │               │ created_at   │
       │               │ updated_at   │
       │               └──────────────┘
       │
┌──────▼───────┐
│  RateLimit   │
├──────────────┤
│ id (PK)      │
│ user_id (FK) │
│ endpoint     │
│ request_count│
│ window_start │
│ window_duration│
└──────────────┘
  idx: (user_id, endpoint)
```

### Model Details

#### User

Represents users authenticated via Google OAuth.

| Field | Type | Description |
|-------|------|-------------|
| `id` | Integer (PK) | Unique identifier |
| `google_sub` | String(255), unique | Google OAuth Subject ID |
| `email` | String(255) | User email |
| `name` | String(255) | Full name |
| `avatar_url` | String(512) | Google avatar URL |
| `created_at` | DateTime | Creation date |
| `updated_at` | DateTime | Last update |

**Relationships**: `posts` (1:N), `rate_limits` (1:N)

#### Post

Blog articles with Markdown support and AI cache.

| Field | Type | Description |
|-------|------|-------------|
| `id` | Integer (PK) | Unique identifier |
| `user_id` | Integer (FK → User) | Post author |
| `title` | String(255) | Article title |
| `slug` | String(255), unique | Friendly URL |
| `body_markdown` | Text | Content in Markdown |
| `body_html` | Text | Content converted to HTML |
| `is_draft` | Boolean | `True` = draft, `False` = published |
| `summary_cached` | Text, nullable | AI-generated summary (cache) |
| `ai_tags_cached` | String(500), nullable | AI-suggested tags (cache) |
| `created_at` | DateTime | Creation date |
| `updated_at` | DateTime | Last update |

**Relationships**: `tags` (N:M via post_tags), `social_posts` (1:N), `author` (N:1 → User)

#### Tag

Tags for categorizing posts.

| Field | Type | Description |
|-------|------|-------------|
| `id` | Integer (PK) | Unique identifier |
| `name` | String(100), unique | Tag name |
| `slug` | String(100), unique | Friendly URL |

**Relationships**: `posts` (N:M via post_tags)

#### SocialPost

AI-generated content for social media.

| Field | Type | Description |
|-------|------|-------------|
| `id` | Integer (PK) | Unique identifier |
| `post_id` | Integer (FK → Post) | Source post |
| `platform` | String(50) | Platform: `"linkedin"` or `"twitter"` |
| `content` | Text | Generated content |
| `created_at` | DateTime | Creation date |
| `updated_at` | DateTime | Last update |

#### RateLimit

Per-user AI API usage control.

| Field | Type | Description |
|-------|------|-------------|
| `id` | Integer (PK) | Unique identifier |
| `user_id` | Integer (FK → User) | Rate-limited user |
| `endpoint` | String(100) | API endpoint |
| `request_count` | Integer | Requests in current window |
| `window_start` | DateTime | Time window start |
| `window_duration` | Integer | Window duration (seconds) |

**Composite index**: `idx_user_endpoint` on `(user_id, endpoint)`

---

## Flask Extensions

| Extension | Variable | Purpose |
|-----------|----------|---------|
| **Flask-SQLAlchemy** | `db` | ORM and database management |
| **Flask-Migrate** | `migrate` | Schema migrations (Alembic) |
| **Flask-Login** | `login_manager` | User session management |
| **Authlib OAuth** | `oauth` | Google OAuth 2.0 integration |
| **Flask-WTF** | `csrf` | CSRF protection for forms |
| **Flask-CORS** | `cors` | CORS configuration for SPA |
| **Flasgger** | `swagger` | Swagger/OpenAPI documentation |

---

## Configuration System

The configuration follows a **class inheritance** pattern:

```
Config (base)
├── DevelopmentConfig    — DEBUG=True, local SQLite
├── ProductionConfig     — HTTPS, PostgreSQL, SECRET_KEY validation
├── UnitTestConfig       — In-memory SQLite, CSRF disabled
├── SeleniumTestConfig   — Temp file SQLite, OAuth bypass
└── SeleniumCSRFTestConfig — Inherits from Selenium + CSRF enabled
```

### Features by Environment

| Feature | Development | Production | UnitTest | Selenium |
|---------|:-----------:|:----------:|:--------:|:--------:|
| DEBUG | ✅ | ❌ | ❌ | ❌ |
| TESTING | ❌ | ❌ | ✅ | ✅ |
| CSRF | ✅ | ✅ | ❌ | ❌* |
| Real OAuth | ✅ | ✅ | Mock | Bypass |
| Database | SQLite (file) | PostgreSQL | SQLite (memory) | SQLite (temp file) |
| SECRET_KEY required | No | Yes | No | No |

\* Except `SeleniumCSRFTestConfig` which enables CSRF

---

## Authentication Flow

```
User                     FlaskBlog              Google OAuth
  │                         │                       │
  │  1. Click "Login"       │                       │
  ├────────────────────────>│                       │
  │                         │                       │
  │  2. Redirect to Google  │                       │
  │<────────────────────────┤                       │
  │                         │                       │
  │  3. Sign in at Google   │                       │
  ├─────────────────────────┼──────────────────────>│
  │                         │                       │
  │  4. Callback with token │                       │
  │<────────────────────────┼───────────────────────┤
  │                         │                       │
  │                         │  5. Fetch userinfo    │
  │                         ├──────────────────────>│
  │                         │                       │
  │                         │  6. User data         │
  │                         │<──────────────────────┤
  │                         │                       │
  │                         │  7. Create/update User in DB
  │                         │  8. login_user(user)
  │                         │                       │
  │  9. Redirect to home    │                       │
  │<────────────────────────┤                       │
  │                         │                       │
  │  Authenticated session ✓│                       │
```

---

## AI Architecture

### Processing Flow

```
Request (POST /ai/*)
      │
      ▼
┌─────────────┐
│ Rate Limit  │──── Exceeded → 429
│   Check     │
└──────┬──────┘
       │ OK
       ▼
┌─────────────┐
│  Request    │──── post_id missing → 400
│ Validation  │──── Post not found → 404
│             │──── Not author → 403
└──────┬──────┘
       │ OK
       ▼
┌─────────────┐
│   Cached?   │──── Yes → Return cached (summary/tags only)
└──────┬──────┘
       │ No
       ▼
┌─────────────┐     ┌──────────┐
│   OpenAI    │──X──│  Gemini  │──X── 500/503
│   (first)   │     │(fallback)│
└──────┬──────┘     └────┬─────┘
       │ OK              │ OK
       ▼                 ▼
┌─────────────────────────┐
│  Save result            │
│  (cache or social_post) │
│  Increment rate limit   │
└────────────┬────────────┘
             │
             ▼
        Response 200
```

### Caching Strategy

| Endpoint | Cache Type | Field | Regenerable |
|----------|-----------|-------|:-----------:|
| `/ai/summary` | Read from Post | `summary_cached` | Manual (clear field) |
| `/ai/tags` | Read from Post | `ai_tags_cached` | Manual (clear field) |
| `/ai/linkedin` | No read cache | `social_post` table | Each request regenerates |
| `/ai/twitter` | No read cache | `social_post` table | Each request regenerates |

---

## Error Handling

The application registers handlers for all relevant HTTP error codes:

| Code | Handler | Template | Additional Action |
|------|---------|----------|-------------------|
| 400 | `bad_request_error` | `errors/400.html` | Log warning |
| 403 | `forbidden_error` | `errors/403.html` | Log warning |
| 404 | `not_found_error` | `errors/404.html` | Log info |
| 500 | `internal_error` | `errors/500.html` | `db.session.rollback()`, Log error |
| Exception | `handle_exception` | `errors/500.html` | `db.session.rollback()`, Log error with traceback |

The generic `Exception` handler catches any unhandled exception, rolls back the DB session, and logs the full error.

---

## Logging

### Configuration

Logging is automatically configured in **non-debug and non-testing environments**:

- **Handler**: `RotatingFileHandler` with size-based rotation
- **Format**: `%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]`
- **File**: `logs/flask-blog.log` (configurable via environment variables)
- **Max size**: 10 MB per file, 10 backup files

### What is Logged

- **Every request**: Method, path, IP, User-Agent
- **Every response**: Method, path, status code
- **Errors**: With appropriate level (warning, error) and traceback when applicable
- **Startup**: Message on application start

---

## Technical Decisions

### Why SQLite in Development?

- **Simplicity**: No need to install/configure a DB server
- **Portability**: The `.db` file can be easily copied/moved
- **Speed**: Ideal for local development with small datasets
- **Production**: Switches to PostgreSQL/MySQL via `DATABASE_URL`

### Why OAuth Without Passwords?

- **Security**: No passwords are stored; authentication is managed by Google
- **Simplified UX**: Single-click sign in
- **Maintenance**: No need to manage password recovery, custom 2FA, etc.

### Why Two AI Providers?

- **Redundancy**: If one provider fails or has issues, the other takes over
- **Flexibility**: Users can configure one or both based on preference/budget
- **Transparent fallback**: The provider switch is invisible to the user

### Why Database-Backed Rate Limiting?

- **Persistence**: Counters survive server restarts
- **Accuracy**: Counts are not lost if the application restarts
- **Per-user**: Each user has their own limits, not a global limit

### Why CSRF Exempt on the AI API?

- AI endpoints are a pure JSON API (not HTML forms)
- Authentication is session-based (cookie)
- CORS protection prevents unauthorized cross-origin requests
- The entire `ai_bp` blueprint is exempt: `csrf.exempt(ai_bp)`

---

[← API Reference](api.md) | [Back to README](../README.md)
