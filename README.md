# FlaskBlog

[![CI](https://github.com/MarAlmagro/flask-blog/workflows/CI/badge.svg)](https://github.com/MarAlmagro/flask-blog/actions/workflows/ci.yml)
[![E2E Tests](https://github.com/MarAlmagro/flask-blog/workflows/E2E%20Tests/badge.svg)](https://github.com/MarAlmagro/flask-blog/actions/workflows/e2e.yml)
[![codecov](https://codecov.io/gh/MarAlmagro/flask-blog/branch/main/graph/badge.svg)](https://codecov.io/gh/MarAlmagro/flask-blog)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A modern Flask-based blog application with Google OAuth authentication, AI-powered content generation (OpenAI and Google Gemini), and a comprehensive automated testing suite (unit, integration, and E2E with Selenium).

> **AI Tools Disclosure**: This project was developed with the assistance of artificial intelligence tools (Windsurf Cascade / Claude). AI was used to support code generation, CI/CD configuration, test creation, documentation, and technical problem-solving. All generated code has been reviewed and validated by the project author.

---

## Table of Contents

- [Features](#features)
- [Quick Start](#quick-start)
- [Documentation](#documentation)
- [Project Structure](#project-structure)
- [Tech Stack](#tech-stack)
- [License](#license)
- [Author](#author)

---

## Features

- **Authentication**: Google OAuth 2.0 with Flask-Login
- **Blog Management**: Create, edit, and view posts with Markdown support
- **Tagging System**: Organize posts with tags (with automatic deduplication)
- **AI Integration**: Summary generation, tag suggestions, and social media conversion (LinkedIn, Twitter) via OpenAI and Google Gemini
- **Rate Limiting**: Per-user AI API usage control with database persistence
- **Security**: CSRF protection, input validation, security headers
- **CORS**: Configured for future SPA integration (React, Vue, etc.)
- **API Documentation**: Interactive Swagger/OpenAPI documentation at `/api/docs/`
- **Comprehensive Testing**: Unit, integration, and E2E tests with Selenium
- **CI/CD**: Automated pipeline with GitHub Actions (linting, testing, security)
- **Responsive Design**: Mobile-friendly UI

---

## Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/MarAlmagro/flask-blog.git
cd flask-blog

# 2. Create and activate virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment variables
cp .env.example .env
# Edit .env with your credentials

# 5. Initialize the database
flask --app manage db upgrade

# 6. (Optional) Seed with sample data
python seed.py

# 7. Run the application
python run.py
```

The application will be available at `http://localhost:5000`

> For detailed instructions, see the [Installation & Setup Guide](docs/setup.md).

---

## Documentation

Full project documentation is organized in the [`docs/`](docs/) directory:

| Document | Description |
|----------|-------------|
| [Installation & Setup Guide](docs/setup.md) | Step-by-step installation, environment variables, database, and production deployment |
| [Usage Guide](docs/usage.md) | How to use the application: authentication, post management, AI features, API |
| [Development Guide](docs/development.md) | Testing, CI/CD, code style, contributing to the project |
| [API Reference](docs/api.md) | AI API endpoints, request/response schemas, rate limiting |
| [Project Architecture](docs/architecture.md) | Code structure, design patterns, data models, technical decisions |

### CI/CD Documentation

| Document | Description |
|----------|-------------|
| [CI/CD Setup Guide](.github/SETUP_CICD.md) | Step-by-step pipeline configuration guide |
| [CI/CD Quick Reference](.github/QUICK_REFERENCE.md) | Common commands and troubleshooting |
| [Workflow Diagrams](.github/WORKFLOW_DIAGRAM.md) | Visual CI/CD flow diagrams |

---

## Project Structure

```
flask-blog/
├── app/                        # Application source code
│   ├── __init__.py             # Application factory and configuration
│   ├── config.py               # Configuration classes per environment
│   ├── extensions.py           # Flask extensions (db, migrate, csrf, etc.)
│   ├── models.py               # Database models (User, Post, Tag, SocialPost, RateLimit)
│   ├── ai/                     # Blueprint: AI integration
│   │   ├── routes.py           # AI API endpoints (summary, tags, linkedin, twitter)
│   │   ├── rate_limit.py       # Persistent per-user rate limiting
│   │   └── exceptions.py       # Custom exceptions
│   ├── auth/                   # Blueprint: authentication
│   │   └── routes.py           # Login/logout with Google OAuth
│   ├── main/                   # Blueprint: main pages
│   │   ├── routes.py           # Home page
│   │   └── templates/          # Main page templates
│   ├── posts/                  # Blueprint: post management
│   │   ├── routes.py           # Post CRUD, markdown, tags
│   │   └── templates/          # Post templates
│   └── templates/              # Shared templates
│       ├── base.html           # Base template with layout
│       └── errors/             # Error pages (400, 403, 404, 500)
├── tests/                      # Full test suite
│   ├── unit/                   # Unit and integration tests
│   │   ├── conftest.py         # pytest fixtures
│   │   ├── test_ai.py          # AI module tests
│   │   ├── test_auth.py        # Authentication tests
│   │   ├── test_models.py      # Model tests
│   │   ├── test_posts.py       # Post tests
│   │   ├── test_main.py        # Main page tests
│   │   └── test_security.py    # Security tests
│   ├── selenium/               # E2E tests with Selenium
│   │   ├── conftest.py         # Selenium fixtures (WebDriver, server)
│   │   ├── base.py             # Base class for E2E tests
│   │   ├── test_auth.py        # E2E: authentication flow
│   │   ├── test_crud.py        # E2E: create, read, edit, delete posts
│   │   ├── test_csrf.py        # E2E: CSRF protection validation
│   │   ├── test_markdown.py    # E2E: markdown rendering
│   │   └── test_tags.py        # E2E: tagging system
│   └── utils/                  # Testing utilities
│       ├── factory.py          # Test data factories
│       ├── selenium_utils.py   # Selenium helpers
│       └── test_data.py        # Shared test data
├── migrations/                 # Database migrations (Alembic)
├── .github/                    # GitHub configuration
│   ├── workflows/              # GitHub Actions (CI + E2E)
│   └── *.md                    # CI/CD documentation
├── docs/                       # Project documentation
├── .env.example                # Environment variables template
├── requirements.txt            # Production dependencies
├── requirements-dev.txt        # Development dependencies (linting, security)
├── run.py                      # Application entry point
├── manage.py                   # Management script (Flask-Migrate)
├── seed.py                     # Sample data script
├── migrate.py                  # Migration script
├── pyproject.toml              # Tool configuration (Black, isort, pytest)
├── pytest.ini                  # pytest configuration
└── LICENSE                     # MIT License
```

---

## Tech Stack

| Category | Technologies |
|----------|-------------|
| **Backend** | Python 3.10+, Flask 3.x, SQLAlchemy, Flask-Migrate (Alembic) |
| **Authentication** | Google OAuth 2.0 (Authlib), Flask-Login |
| **AI** | OpenAI API, Google Gemini API |
| **Database** | SQLite (development), PostgreSQL/MySQL (production) |
| **Security** | Flask-WTF (CSRF), Flask-CORS, Bandit, Safety |
| **Testing** | pytest, Selenium WebDriver, pytest-cov |
| **CI/CD** | GitHub Actions (lint, test, security scan, E2E) |
| **Code Quality** | Black, isort, flake8, pylint, mypy |
| **API Documentation** | Flasgger (Swagger/OpenAPI) |

---

## License

This project is licensed under the [MIT License](LICENSE).

Copyright (c) 2025 María del Mar Almagro Moreno

---

## Author

**María del Mar Almagro Moreno** - [@MarAlmagro](https://github.com/MarAlmagro)

> This project was developed with the assistance of artificial intelligence tools (Windsurf Cascade / Claude) to support code generation, testing, CI/CD, and documentation.
