# Development Guide

[← Back to README](../README.md)

---

## Table of Contents

- [Development Environment](#development-environment)
- [Testing](#testing)
- [Code Quality](#code-quality)
- [CI/CD Pipeline](#cicd-pipeline)
- [Git Workflow](#git-workflow)
- [Contributing](#contributing)

---

## Development Environment

### Initial Setup

```bash
# Clone and install
git clone https://github.com/MarAlmagro/flask-blog.git
cd flask-blog
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS/Linux

# Install ALL dependencies (production + development)
pip install -r requirements-dev.txt
```

### Development Dependencies

The `requirements-dev.txt` file includes additional tools:

| Tool | Version | Purpose |
|------|---------|---------|
| **black** | 25.1.0 | Automatic code formatting |
| **isort** | 7.0.0 | Import sorting |
| **flake8** | 7.3.0 | Linting and code style |
| **pylint** | 4.0.3 | Advanced static analysis |
| **bandit** | 1.9.0 | Code security scanning |
| **safety** | 3.3.4 | Dependency vulnerability scanning |
| **mypy** | 1.14.1 | Type checking (optional) |

### Editor Configuration

The project includes tool configuration in `pyproject.toml`:

- **Black**: Max line length 127, target Python 3.10+
- **isort**: Black-compatible profile
- **pytest**: Test paths, markers, and coverage settings

---

## Testing

### Test Structure

```
tests/
├── unit/                   # Unit and integration tests
│   ├── conftest.py         # Shared fixtures (app, client, db, users)
│   ├── test_ai.py          # AI module tests (API mocking)
│   ├── test_auth.py        # OAuth authentication tests
│   ├── test_models.py      # Data model tests
│   ├── test_posts.py       # Post CRUD tests
│   ├── test_main.py        # Main page tests
│   └── test_security.py    # Security tests (CSRF, headers, etc.)
├── selenium/               # End-to-End tests
│   ├── conftest.py         # Selenium fixtures (WebDriver, Flask server)
│   ├── base.py             # Base class for E2E tests
│   ├── test_auth.py        # E2E: full authentication flow
│   ├── test_crud.py        # E2E: create, read, edit posts
│   ├── test_csrf.py        # E2E: CSRF protection validation
│   ├── test_markdown.py    # E2E: markdown rendering
│   └── test_tags.py        # E2E: tagging system
└── utils/                  # Shared utilities
    ├── factory.py          # Test data factories
    ├── selenium_utils.py   # Selenium interaction helpers
    └── test_data.py        # Reusable test data
```

### Running Tests

```bash
# All tests
pytest

# Unit tests only
pytest tests/unit/

# E2E tests only (requires Chrome installed)
pytest tests/selenium/

# A specific test file
pytest tests/unit/test_posts.py

# A specific test
pytest tests/unit/test_posts.py::test_create_post -v

# With verbose output and prints
pytest tests/unit/ -v -s
```

### Test Coverage

```bash
# Run with coverage report in terminal
pytest --cov=app --cov-report=term-missing

# Generate HTML report (opens in htmlcov/index.html)
pytest --cov=app --cov-report=html

# Minimum recommended coverage: 80%
# Target: 90%+
```

### E2E Tests with Selenium

E2E tests use **Selenium WebDriver** with **headless Chrome**.

**Requirements:**
- Google Chrome installed
- ChromeDriver (automatically installed by `webdriver-manager`)

```bash
# Run all E2E tests
pytest tests/selenium/ -v

# E2E tests for a specific module
pytest tests/selenium/test_crud.py -v
```

### CSRF Tests

CSRF tests are separated and run with a special configuration:

```bash
# Windows
set CSRF_TEST=1
pytest tests/selenium/test_csrf.py -v

# macOS/Linux
CSRF_TEST=1 pytest tests/selenium/test_csrf.py -v
```

### Test Configurations

| Config | Database | CSRF | OAuth | Use |
|--------|----------|------|-------|-----|
| `UnitTestConfig` | SQLite in-memory | Disabled | Mock | Unit tests |
| `SeleniumTestConfig` | SQLite temp file | Disabled | Bypass | E2E tests |
| `SeleniumCSRFTestConfig` | SQLite temp file | Enabled | Bypass | CSRF tests |

---

## Code Quality

### Automatic Formatting

```bash
# Check formatting (without modifying files)
black --check app/ tests/ run.py manage.py

# Apply automatic formatting
black app/ tests/ run.py manage.py
```

### Import Sorting

```bash
# Check sorting
isort --check-only app/ tests/ run.py manage.py

# Apply automatic sorting
isort app/ tests/ run.py manage.py
```

### Linting

```bash
# Run flake8
flake8 app/ tests/
```

Configuration in `.flake8`:
- Max line length: 127 characters (Black-compatible)
- Max complexity: 10
- Excludes: `.venv`, `migrations`, build artifacts

### Security Scanning

```bash
# Static security analysis
bandit -r app/

# High/medium severity only
bandit -r app/ -ll

# Dependency vulnerabilities
safety check
```

### Quick Command: Verify Everything

```bash
# Check formatting + imports + linting + tests
black --check app/ tests/ run.py manage.py && isort --check-only app/ tests/ run.py manage.py && flake8 app/ tests/ && pytest tests/unit/ -q
```

```bash
# Auto-fix formatting and imports
black app/ tests/ run.py manage.py && isort app/ tests/ run.py manage.py
```

---

## CI/CD Pipeline

The project uses **GitHub Actions** with two workflows:

### CI Workflow (`.github/workflows/ci.yml`)

**Trigger**: Push to `main`/`development`, Pull Requests

| Job | Python | Duration | What it does |
|-----|--------|----------|-------------|
| Code Quality Checks | 3.10 | ~45s | Black, isort, flake8 |
| Unit & Integration Tests | 3.10, 3.11, 3.12 | ~1.5 min | pytest + coverage |
| Security Scan | 3.10 | ~1 min | Bandit + Safety |

**Total duration**: ~2-3 minutes (parallel jobs)

### E2E Workflow (`.github/workflows/e2e.yml`)

**Trigger**: Manual, push to `main`, PRs with `e2e-test` label

| Job | Duration | What it does |
|-----|----------|-------------|
| Selenium E2E Tests | ~5 min | Full tests with headless Chrome |
| CSRF E2E Tests | ~3 min | CSRF-specific tests |

**Total duration**: ~5-8 minutes

### Running E2E Manually

1. Go to the **Actions** tab on GitHub
2. Select **E2E Tests**
3. Click **Run workflow**
4. Or add the `e2e-test` label to a Pull Request

### Artifacts on Failure

If an E2E test fails, the following are automatically uploaded:
- **Screenshots**: Screenshots captured at the moment of failure
- **Logs**: Flask, Selenium, and ChromeDriver logs
- **Retention**: 7 days

### Codecov (Optional)

To enable coverage reports on GitHub:

1. Sign up at [codecov.io](https://codecov.io) with your GitHub account
2. Add the repository
3. Add the `CODECOV_TOKEN` secret in **Settings → Secrets → Actions**

> For detailed CI/CD documentation, see:
> - [CI/CD Setup Guide](../.github/SETUP_CICD.md)
> - [Quick Reference](../.github/QUICK_REFERENCE.md)
> - [Workflow Diagrams](../.github/WORKFLOW_DIAGRAM.md)

---

## Git Workflow

### Branches

| Branch | Purpose |
|--------|---------|
| `main` | Stable code, ready for production |
| `development` | Integration branch for development |
| `feature/*` | Individual feature branches |

### Commit Convention

**Conventional Commits** are recommended:

```bash
feat(posts): add tag deduplication
fix(auth): fix redirect after login
test(selenium): add tag creation tests
docs(readme): update installation instructions
style(app): apply Black formatting
refactor(models): simplify user queries
ci(workflows): update Python versions
```

**Format**: `type(scope): description`

**Types**:
- `feat` — New feature
- `fix` — Bug fix
- `test` — Add or modify tests
- `docs` — Documentation
- `style` — Formatting (no logic changes)
- `refactor` — Code refactoring
- `ci` — CI/CD changes
- `chore` — Maintenance tasks

---

## Contributing

### Process

1. **Create a branch** from `development`:
   ```bash
   git checkout development
   git pull origin development
   git checkout -b feature/my-new-feature
   ```

2. **Develop** with tests:
   - Write tests before or alongside the code
   - Make sure all tests pass

3. **Verify quality**:
   ```bash
   black app/ tests/ run.py manage.py
   isort app/ tests/ run.py manage.py
   flake8 app/ tests/
   pytest
   ```

4. **Commit and push**:
   ```bash
   git add .
   git commit -m "feat(module): description of change"
   git push origin feature/my-new-feature
   ```

5. **Create a Pull Request** to `development`:
   - Describe the changes made
   - CI checks will run automatically
   - If it affects the UI, add the `e2e-test` label

6. **Review and merge** after approval and green checks

### Branch Protection Rules (Recommended)

Configure in **Settings → Branches → Branch protection rules** for `main`:

- ✅ Require status checks to pass before merging
- ✅ Require branches to be up to date before merging
- Required checks: `Code Quality Checks`, `Unit & Integration Tests`, `Security Scan`

---

[← Usage Guide](usage.md) | [Back to README](../README.md) | [API Reference →](api.md)
