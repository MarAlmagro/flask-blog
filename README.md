# FlaskBlog

A modern Flask-based blog application with Google OAuth authentication, AI-powered content suggestions, and comprehensive E2E testing.

## Features

- **User Authentication**: Google OAuth 2.0 integration
- **Blog Management**: Create, edit, and view blog posts with Markdown support
- **Tagging System**: Organize posts with tags (with deduplication)
- **AI Integration**: OpenAI and Google Gemini API support for content suggestions
- **Social Media**: Generate social media posts from blog content
- **CSRF Protection**: Secure form submissions
- **CORS Support**: Configured for future SPA integration
- **API Documentation**: Interactive Swagger/OpenAPI documentation at `/api/docs/`
- **Responsive Design**: Mobile-friendly UI

## Requirements

- **Python 3.10+**
- Virtual environment (venv)
- Google OAuth credentials
- (Optional) OpenAI API key
- (Optional) Google Gemini API key

## Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd flask-blog
```

### 2. Create and activate virtual environment

```bash
python -m venv .venv

# On Windows
.venv\Scripts\activate

# On macOS/Linux
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up environment variables

Copy the example environment file and configure it:

```bash
cp .env.example .env
```

Edit `.env` and fill in your credentials:

#### SECRET_KEY (Required)
Generate a secure random key using one of these methods:

```bash
# Method 1: Using Python secrets module (recommended)
python -c "import secrets; print(secrets.token_hex(32))"

# Method 2: Using OpenSSL
openssl rand -hex 32

# Method 3: Using the project's virtual environment
.venv\Scripts\python -c "import secrets; print(secrets.token_hex(32))"  # Windows
.venv/bin/python -c "import secrets; print(secrets.token_hex(32))"      # Linux/Mac
```

**CRITICAL**: Never use the default value in production. The SECRET_KEY is used for:
- Session encryption
- CSRF token generation
- Password reset tokens
- Other cryptographic operations

#### OAuth Credentials
- `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET`: Get from [Google Cloud Console](https://console.cloud.google.com/apis/credentials)

#### AI API Keys (Optional)
- `OPENAI_API_KEY`: Get from [OpenAI Platform](https://platform.openai.com/api-keys)
- `GEMINI_API_KEY`: Get from [Google AI Studio](https://makersuite.google.com/app/apikey)

### 5. Initialize the database

```bash
# Create initial migration (only needed once, already done)
flask --app manage db migrate -m "Initial migration"

# Apply migrations to create tables
flask --app manage db upgrade
```

## Running the Application

### Development Server

The application uses `DevelopmentConfig` by default when running via `run.py`:

```bash
# Make sure your virtual environment is activated
python run.py
```

The application will be available at `http://localhost:5000`

**Note**: The `run.py` script automatically uses `DevelopmentConfig`, which:
- Enables debug mode for detailed error messages
- Uses SQLite database (`flaskblog.db` in project root)
- Allows development without setting `SECRET_KEY` (uses a default dev key)
- Auto-reloads on code changes

**For production deployment**, you must:
1. Set the `FLASK_ENV=production` environment variable
2. Set a secure `SECRET_KEY` in your environment
3. Configure `DATABASE_URL` for your production database (PostgreSQL/MySQL)
4. Use a production WSGI server (e.g., Gunicorn, uWSGI)

## Database Migrations

This project uses **Flask-Migrate** (Alembic) for database migrations.

### Common Commands

```bash
# Create a new migration after model changes
flask --app manage db migrate -m "Description of changes"

# Apply pending migrations
flask --app manage db upgrade

# Revert last migration
flask --app manage db downgrade

# Show migration history
flask --app manage db history

# Show current migration version
flask --app manage db current
```

### Migration Workflow

1. **Make changes to your models** in `app/models.py`
2. **Generate migration**: `flask --app manage db migrate -m "Add new field to Post"`
3. **Review the migration** in `migrations/versions/`
4. **Apply the migration**: `flask --app manage db upgrade`

## Testing

### Run all tests

```bash
pytest
```

### Run specific test suites

```bash
# Unit tests only
pytest tests/unit/

# Selenium E2E tests
pytest tests/selenium/

# With coverage report
pytest --cov=app --cov-report=html
```

### CSRF Tests

CSRF tests are skipped by default. To run them:

```python
# Set environment variable
export CSRF_TEST=1  # On macOS/Linux
set CSRF_TEST=1     # On Windows

# Run CSRF tests
pytest tests/selenium/test_csrf.py
```

## Project Structure

```
flask-blog/
├── app/
│   ├── __init__.py          # App factory with error handlers
│   ├── extensions.py        # Flask extensions (db, migrate, etc.)
│   ├── models.py            # Database models
│   ├── config.py            # Configuration classes
│   ├── ai/                  # AI integration blueprint
│   ├── auth/                # Authentication blueprint
│   ├── main/                # Main pages blueprint
│   ├── posts/               # Blog posts blueprint
│   └── templates/           # Shared templates
│       ├── base.html        # Base template
│       └── errors/          # Error pages (404, 500)
├── migrations/              # Database migrations (Alembic)
├── tests/
│   ├── unit/                # Unit tests
│   ├── selenium/            # E2E tests
│   └── utils/               # Test utilities
├── .env.example             # Environment variables template
├── .gitignore              # Git ignore rules
├── requirements.txt         # Python dependencies (pinned versions)
├── manage.py               # Flask-Migrate management script
├── run.py                  # Application entry point
└── README.md               # This file
```

## API Documentation

Interactive API documentation is available via Swagger UI when the application is running:

- **URL**: `http://localhost:5000/api/docs/`
- **Endpoints documented**: All AI-powered content generation endpoints
- **Features**: Request/response schemas, parameter descriptions, and examples

The API documentation includes:
- `POST /ai/summary` - Generate post summaries
- `POST /ai/tags` - Generate tag suggestions
- `POST /ai/linkedin` - Convert posts to LinkedIn format
- `POST /ai/twitter` - Convert posts to Twitter threads

## CORS Configuration

CORS is pre-configured for future Single Page Application (SPA) integration:

**Default allowed origins** (development):
- `http://localhost:3000` (React, Next.js default)
- `http://localhost:5173` (Vite default)

**To customize CORS origins**, set the `CORS_ORIGINS` environment variable:

```bash
# Single origin
CORS_ORIGINS=http://localhost:8080

# Multiple origins (comma-separated)
CORS_ORIGINS=http://localhost:3000,http://localhost:5173,https://yourdomain.com
```

**CORS features enabled**:
- Credentials support (cookies, authorization headers)
- Common headers: `Content-Type`, `Authorization`, `X-CSRF-TOKEN`
- Methods: `GET`, `POST`, `PUT`, `DELETE`, `OPTIONS`

## Configuration

The application supports multiple configurations:

- **DevelopmentConfig**: For local development (SQLite database)
- **ProductionConfig**: For production deployment
- **UnitTestConfig**: For unit tests (in-memory SQLite, CSRF disabled)
- **SeleniumTestConfig**: For E2E tests (separate test database, CSRF disabled)
- **SeleniumCSRFTestConfig**: For CSRF-specific E2E tests (CSRF enabled)

### Environment Variables

All configuration can be customized via environment variables:

**Database**:
- `DEV_DB_PATH` - Development database path (default: `flaskblog.db`)
- `DEV_DATABASE_URL` - Development database URL (overrides `DEV_DB_PATH`)
- `DATABASE_URL` - Production database URL (required for production)

**Logging**:
- `LOG_DIR` - Log file directory (default: `logs/`)
- `LOG_FILE` - Log file name (default: `flask-blog.log`)
- `LOG_MAX_BYTES` - Max log file size (default: 10MB)
- `LOG_BACKUP_COUNT` - Number of backup log files (default: 10)

## Contributing

1. Create a feature branch: `git checkout -b feature/your-feature-name`
2. Make your changes
3. Run tests: `pytest`
4. Commit with conventional commits: `git commit -m "feat(posts): add tag deduplication"`
5. Push and create a pull request

## License

[Your License Here]

## Acknowledgments

- Flask framework and extensions
- Google OAuth integration
- OpenAI and Google Gemini APIs
