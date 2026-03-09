# CI/CD Setup Guide

This document provides step-by-step instructions for setting up and using the GitHub Actions CI/CD pipeline.

## Quick Start

After pushing these changes to GitHub, the CI/CD pipeline will automatically run on:
- Every push to `main` or `development` branches
- Every pull request to these branches

## Files Created

### Workflow Files
- `.github/workflows/ci.yml` - Main CI pipeline (lint, test, security)
- `.github/workflows/e2e.yml` - E2E Selenium tests

### Configuration Files
- `.flake8` - Flake8 linting configuration
- `pyproject.toml` - Black, isort, pytest, and coverage configuration
- `requirements-dev.txt` - Development dependencies for code quality tools

## First-Time Setup

### 1. Set Up Codecov (Optional but Recommended)

1. Visit https://codecov.io and sign in with GitHub
2. Add your `flask-blog` repository
3. Get your Codecov token
4. Add to GitHub repository secrets:
   - Go to: Settings → Secrets and variables → Actions
   - Click "New repository secret"
   - Name: `CODECOV_TOKEN`
   - Value: [paste your token]

### 2. Configure Branch Protection

1. Go to: Settings → Branches → Add branch protection rule
2. Branch name pattern: `main`
3. Enable:
   - ✅ Require status checks to pass before merging
   - ✅ Require branches to be up to date before merging
   - Select: `Code Quality Checks`, `Unit & Integration Tests`, `Security Scan`
4. Save changes

## Workflow Details

### CI Workflow (Fast - ~3 minutes)

**Runs on**: Every push, every PR

**Jobs**:
1. **Code Quality Checks** (Python 3.10)
   - Black formatting verification
   - isort import sorting verification
   - flake8 linting

2. **Unit & Integration Tests** (Python 3.10, 3.11, 3.12 matrix)
   - Run all unit tests
   - Generate coverage report
   - Upload coverage to Codecov (Python 3.10 only)

3. **Security Scan** (Python 3.10)
   - Bandit security scanner
   - Safety dependency vulnerability check

**When it fails**:
- Check the Actions tab for detailed logs
- Common issues:
  - Formatting: Run `black app/ tests/ run.py manage.py`
  - Imports: Run `isort app/ tests/ run.py manage.py`
  - Tests: Run `pytest tests/unit/` locally

### E2E Workflow (Slower - ~8 minutes)

**Runs on**:
- Manual trigger (Actions tab → E2E Tests → Run workflow)
- Push to `main` branch
- PRs labeled with `e2e-test`

**Jobs**:
1. **Selenium E2E Tests**
   - Set up Chrome and ChromeDriver
   - Run all Selenium tests
   - Upload screenshots on failure
   - Upload logs on failure

2. **CSRF E2E Tests**
   - Run CSRF-specific tests separately
   - Validate CSRF protection mechanisms

**When it fails**:
- Check uploaded artifacts (screenshots, logs)
- Run locally: `pytest tests/selenium/ -v`

## Local Development Workflow

### Before Committing

```bash
# Install dev dependencies (first time only)
pip install -r requirements-dev.txt

# Format code
black app/ tests/ run.py manage.py
isort app/ tests/ run.py manage.py

# Check for issues
flake8 app/ tests/

# Run tests
pytest tests/unit/ -v

# Optional: Run E2E tests
pytest tests/selenium/ -v
```

### Pre-commit Hook (Optional)

Create `.git/hooks/pre-commit`:

```bash
#!/bin/bash
set -e

echo "Running pre-commit checks..."

# Format code
black app/ tests/ run.py manage.py
isort app/ tests/ run.py manage.py

# Lint
flake8 app/ tests/

# Run unit tests
pytest tests/unit/ -q

echo "✓ All checks passed!"
```

Make it executable:
```bash
chmod +x .git/hooks/pre-commit
```

## Triggering E2E Tests

### Method 1: Manual Workflow Dispatch
1. Go to Actions tab
2. Select "E2E Tests" workflow
3. Click "Run workflow"
4. Select branch and click "Run workflow"

### Method 2: PR Label
Add the `e2e-test` label to any pull request to automatically trigger E2E tests.

### Method 3: Push to Main
E2E tests automatically run on every push to the `main` branch.

## Troubleshooting

### CI Fails with "Black would reformat X files"
```bash
# Auto-fix formatting
black app/ tests/ run.py manage.py
git add .
git commit -m "style: apply black formatting"
```

### CI Fails with "isort would reformat imports"
```bash
# Auto-fix imports
isort app/ tests/ run.py manage.py
git add .
git commit -m "style: apply isort import sorting"
```

### E2E Tests Fail Locally but Pass in CI
- CI uses headless Chrome; ensure `HEADLESS=true` locally
- Check ChromeDriver version compatibility
- Verify test database is clean

### Security Scan Warnings
- Review Bandit warnings (some may be false positives)
- Update dependencies with known vulnerabilities: `pip install --upgrade <package>`

## Viewing Results

### Actions Tab
- All workflow runs appear in the Actions tab
- Click any run to see detailed logs
- Download artifacts (screenshots, logs) from failed E2E tests

### Pull Requests
- Status checks appear at the bottom of each PR
- Required checks must pass before merging
- Click "Details" next to any check for logs

### Codecov Dashboard
- Visit https://app.codecov.io/gh/MarAlmagro/flask-blog
- View coverage trends over time
- See file-by-file coverage breakdown

## Cost and Limits

GitHub Actions is free for public repositories with these limits:
- 2,000 minutes/month for private repositories
- Unlimited for public repositories

**Typical usage**:
- CI workflow: ~3 minutes
- E2E workflow: ~8 minutes
- Per commit: ~3 minutes (CI only)
- Per PR merge: ~11 minutes (CI + E2E)

**Monthly estimate** (10 commits/week, 2 PRs/week):
- (40 commits × 3 min) + (8 PRs × 11 min) = 208 minutes/month
- Well within free tier limits

## Best Practices

1. **Run checks locally before pushing**
   - Saves CI minutes
   - Faster feedback loop

2. **Use draft PRs for work-in-progress**
   - CI still runs but doesn't block merging
   - Mark as "Ready for review" when checks pass

3. **Trigger E2E tests selectively**
   - Only run on PRs that affect UI/E2E logic
   - Use the `e2e-test` label for targeted testing

4. **Keep dependencies updated**
   - Run `safety check` regularly
   - Update pinned versions in requirements.txt

5. **Monitor coverage trends**
   - Aim for 80%+ coverage
   - Don't decrease coverage with new code

## Future Enhancements

Possible additions to the CI/CD pipeline:

- **Performance Testing**: Add benchmark tests
- **Documentation**: Auto-generate API docs
- **Deployment**: Auto-deploy to staging/production
- **Notifications**: Slack/Discord webhooks for failures
- **Dependency Updates**: Dependabot configuration
- **Container Scanning**: Docker image vulnerability scanning

## Support

For issues with the CI/CD pipeline:
1. Check this guide
2. Review workflow logs in Actions tab
3. Open an issue with the `ci/cd` label
