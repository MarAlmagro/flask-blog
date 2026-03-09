# Installation & Setup Guide

[← Back to README](../README.md)

---

## Table of Contents

- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Environment Variables](#environment-variables)
- [Database](#database)
- [Sample Data](#sample-data)
- [Running the Application](#running-the-application)
- [Production Deployment](#production-deployment)

---

## Prerequisites

- **Python 3.10 or higher** — [Download](https://www.python.org/downloads/)
- **Git** — [Download](https://git-scm.com/downloads)
- **Google OAuth credentials** (required for authentication)
- **(Optional)** OpenAI API key — [Get one](https://platform.openai.com/api-keys)
- **(Optional)** Google Gemini API key — [Get one](https://makersuite.google.com/app/apikey)

---

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/MarAlmagro/flask-blog.git
cd flask-blog
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
```

**Activate the environment:**

| Operating System | Command |
|------------------|---------|
| Windows (PowerShell) | `.venv\Scripts\Activate.ps1` |
| Windows (CMD) | `.venv\Scripts\activate.bat` |
| macOS / Linux | `source .venv/bin/activate` |

> Verify the environment is active: the prompt should show `(.venv)` at the beginning.

### 3. Install dependencies

```bash
# Production dependencies
pip install -r requirements.txt

# (Optional) Development dependencies (linting, security, formatting)
pip install -r requirements-dev.txt
```

### 4. Configure environment variables

```bash
# Copy the template
cp .env.example .env    # macOS/Linux
copy .env.example .env  # Windows CMD
```

Edit the `.env` file with your credentials. See [Environment Variables](#environment-variables) for details.

### 5. Initialize the database

```bash
flask --app manage db upgrade
```

### 6. Run the application

```bash
python run.py
```

Open `http://localhost:5000` in your browser.

---

## Environment Variables

The `.env.example` file contains a template with all available variables. Details for each are provided below:

### Required

#### `SECRET_KEY`

Secret key for session encryption, CSRF tokens, and cryptographic operations.

**Generate a secure key:**

```bash
# Recommended method
python -c "import secrets; print(secrets.token_hex(32))"

# Alternative with OpenSSL
openssl rand -hex 32
```

> **IMPORTANT**: Never use the default value in production. In development, the application uses a temporary key automatically.

#### `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET`

Credentials for Google OAuth 2.0 authentication.

**How to obtain them:**

1. Go to [Google Cloud Console](https://console.cloud.google.com/apis/credentials)
2. Create a new project (or select an existing one)
3. Go to **APIs & Services → Credentials**
4. Create credentials → **OAuth 2.0 Client ID**
5. Application type: **Web application**
6. Add authorized redirect URI: `http://localhost:5000/auth/callback`
7. Copy the Client ID and Client Secret to your `.env` file

### Optional — AI API

#### `OPENAI_API_KEY`

OpenAI API key for GPT-powered content generation.

- Get one at: [OpenAI Platform](https://platform.openai.com/api-keys)

#### `GEMINI_API_KEY`

Google Gemini API key as an alternative/complement to OpenAI.

- Get one at: [Google AI Studio](https://makersuite.google.com/app/apikey)

> If no AI keys are configured, content generation features will be disabled, but the rest of the application will work normally.

### Optional — Advanced Configuration

#### Database

| Variable | Description | Default |
|----------|-------------|---------|
| `DEV_DB_PATH` | SQLite file path in development | `flaskblog.db` |
| `DEV_DATABASE_URL` | Full database URL in development (overrides `DEV_DB_PATH`) | — |
| `DATABASE_URL` | Production database URL (PostgreSQL/MySQL) | — |

#### CORS

| Variable | Description | Default |
|----------|-------------|---------|
| `CORS_ORIGINS` | Allowed origins (comma-separated) | `http://localhost:3000,http://localhost:5173` |

#### Logging

| Variable | Description | Default |
|----------|-------------|---------|
| `LOG_DIR` | Log file directory | `logs/` |
| `LOG_FILE` | Log file name | `flask-blog.log` |
| `LOG_MAX_BYTES` | Max size per log file | `10240000` (10 MB) |
| `LOG_BACKUP_COUNT` | Number of backup log files | `10` |

---

## Database

### Development (SQLite)

In development, the application uses SQLite by default. The `flaskblog.db` file is created automatically in the project root.

### Migrations

The project uses **Flask-Migrate** (Alembic) to manage database schema changes.

#### Common commands

```bash
# Apply pending migrations
flask --app manage db upgrade

# Create a new migration after modifying models
flask --app manage db migrate -m "Description of change"

# Revert last migration
flask --app manage db downgrade

# View migration history
flask --app manage db history

# View current version
flask --app manage db current
```

#### Migration workflow

1. Modify models in `app/models.py`
2. Generate the migration: `flask --app manage db migrate -m "Add field X to Post"`
3. Review the generated file in `migrations/versions/`
4. Apply the migration: `flask --app manage db upgrade`

### Production (PostgreSQL/MySQL)

For production, configure the `DATABASE_URL` variable:

```bash
# PostgreSQL
DATABASE_URL=postgresql://user:password@host:5432/flaskblog

# MySQL
DATABASE_URL=mysql://user:password@host:3306/flaskblog
```

---

## Sample Data

The `seed.py` script populates the database with realistic data for development and testing:

```bash
python seed.py
```

**Data created:**

- **3 users** with mock Google OAuth data
- **10 tags** (Python, Flask, Web Development, Tutorial, etc.)
- **8 posts** with Markdown content (6 published, 2 drafts)
- **Social posts** generated (LinkedIn, Twitter) for published posts

> **Warning**: `seed.py` drops all existing data before populating the database. Use only in development.

---

## Running the Application

### Development Server

```bash
python run.py
```

This starts the application with `DevelopmentConfig`, which:

- Enables debug mode with auto-reload on code changes
- Uses SQLite as the database
- Allows running without setting `SECRET_KEY` (uses a temporary key)
- Shows detailed error messages

The application will be available at: `http://localhost:5000`

### Available Configurations

| Configuration | Use | Database |
|---------------|-----|----------|
| `DevelopmentConfig` | Local development | SQLite (file) |
| `ProductionConfig` | Production | PostgreSQL/MySQL |
| `UnitTestConfig` | Unit tests | SQLite (in-memory) |
| `SeleniumTestConfig` | E2E tests | SQLite (temp file) |
| `SeleniumCSRFTestConfig` | E2E tests with CSRF | SQLite (temp file) |

---

## Production Deployment

### Requirements

1. **Set required environment variables:**

   ```bash
   export FLASK_ENV=production
   export SECRET_KEY=<your-generated-secret-key>
   export DATABASE_URL=postgresql://user:pass@host:5432/flaskblog
   export GOOGLE_CLIENT_ID=<your-client-id>
   export GOOGLE_CLIENT_SECRET=<your-client-secret>
   ```

2. **Use a production WSGI server** (do not use `run.py`):

   ```bash
   # With Gunicorn (recommended)
   pip install gunicorn
   gunicorn "app:create_app('app.config.ProductionConfig')" --bind 0.0.0.0:8000 --workers 4

   # With uWSGI
   pip install uwsgi
   uwsgi --http :8000 --module "app:create_app('app.config.ProductionConfig')" --master --processes 4
   ```

3. **Apply migrations in production:**

   ```bash
   flask --app manage db upgrade
   ```

### Production Checklist

- [ ] `SECRET_KEY` set with a secure, unique value
- [ ] `DATABASE_URL` pointing to PostgreSQL/MySQL
- [ ] OAuth credentials configured with production redirect URI
- [ ] HTTPS enabled (Let's Encrypt or custom certificate)
- [ ] WSGI server configured (Gunicorn/uWSGI)
- [ ] Reverse proxy configured (Nginx/Apache)
- [ ] Logging configured and log directory with correct permissions
- [ ] AI environment variables set if AI features are used

---

[← Back to README](../README.md) | [Usage Guide →](usage.md)
