# CI/CD Quick Reference

## 🚀 Quick Commands

### Before Committing
```bash
# Auto-fix everything
black app/ tests/ run.py manage.py && isort app/ tests/ run.py manage.py

# Check for issues
flake8 app/ tests/ && pytest tests/unit/ -q
```

### Run Full CI Locally
```bash
# All checks
black --check app/ tests/ run.py manage.py && \
isort --check-only app/ tests/ run.py manage.py && \
flake8 app/ tests/ && \
pytest tests/unit/ --cov=app
```

### Run E2E Tests
```bash
# All E2E tests
pytest tests/selenium/ -v

# Specific E2E test
pytest tests/selenium/test_auth.py -v

# CSRF tests
CSRF_TEST=1 pytest tests/selenium/test_csrf.py -v
```

## 📊 CI/CD Workflows

| Workflow | Trigger | Duration | Purpose |
|----------|---------|----------|---------|
| **CI** | Push, PR | ~3 min | Lint, test, security |
| **E2E** | Manual, Label, Main push | ~8 min | Selenium tests |

## 🔧 Common Fixes

### Black Formatting Error
```bash
black app/ tests/ run.py manage.py
git add . && git commit -m "style: apply black formatting"
```

### isort Import Error
```bash
isort app/ tests/ run.py manage.py
git add . && git commit -m "style: fix import sorting"
```

### Flake8 Linting Error
```bash
# View errors
flake8 app/ tests/

# Common issues:
# - Unused imports: Remove them
# - Line too long: Black handles this
# - Undefined names: Fix typos or add imports
```

### Test Failures
```bash
# Run specific test
pytest tests/unit/test_auth.py::test_login -v

# Debug with print statements
pytest tests/unit/test_auth.py -v -s

# Run with coverage
pytest tests/unit/ --cov=app --cov-report=term-missing
```

## 🎯 Workflow Triggers

### Automatic
- **Push to `main` or `development`**: Runs CI
- **Open/Update PR**: Runs CI
- **Push to `main`**: Runs CI + E2E

### Manual
- **Actions Tab → E2E Tests → Run workflow**: Runs E2E
- **Add `e2e-test` label to PR**: Runs E2E

## 📝 Status Checks

### Required (Block Merge)
- ✅ Code Quality Checks
- ✅ Unit & Integration Tests (3.10, 3.11, 3.12)
- ✅ Security Scan

### Optional (Informational)
- 📊 Codecov Coverage Report

## 🔍 Debugging Failed Runs

1. **Go to Actions tab**
2. **Click failed workflow run**
3. **Click failed job**
4. **Expand failed step**
5. **Read error message**
6. **Fix locally and push**

## 📦 Dependencies

### Install Dev Tools
```bash
pip install -r requirements-dev.txt
```

### Update Dependencies
```bash
# Check for vulnerabilities
safety check

# Update specific package
pip install --upgrade flask

# Freeze updated versions
pip freeze > requirements.txt
```

## 🎨 Code Style

### Black
- Line length: 127
- Target: Python 3.10+

### isort
- Profile: black
- Line length: 127

### flake8
- Max line length: 127
- Max complexity: 10

## 🧪 Test Coverage

### View HTML Report
```bash
pytest --cov=app --cov-report=html
# Open htmlcov/index.html in browser
```

### Target Coverage
- **Minimum**: 80%
- **Goal**: 90%+

## 🔐 Security

### Bandit Scan
```bash
# Full scan
bandit -r app/

# Only high/medium severity
bandit -r app/ -ll
```

### Dependency Check
```bash
safety check
```

## 📈 Monitoring

### GitHub Actions Usage
- Settings → Billing → Usage this month
- Free tier: 2,000 min/month (private repos)
- Public repos: Unlimited

### Codecov Dashboard
- https://app.codecov.io/gh/MarAlmagro/flask-blog
- Track coverage trends
- Identify uncovered code

## 🏷️ Commit Conventions

Use conventional commits for better changelog:

```bash
git commit -m "feat(auth): add password reset"
git commit -m "fix(posts): resolve markdown rendering bug"
git commit -m "test(selenium): add tag creation tests"
git commit -m "docs(readme): update installation steps"
git commit -m "style(app): apply black formatting"
git commit -m "refactor(models): simplify user queries"
git commit -m "ci(workflows): update Python versions"
```

## 🚨 Breaking the Build?

**Don't panic!** Fix it quickly:

```bash
# 1. Pull latest
git pull origin development

# 2. Run checks locally
black --check app/ tests/ run.py manage.py
isort --check-only app/ tests/ run.py manage.py
flake8 app/ tests/
pytest tests/unit/

# 3. Fix issues
black app/ tests/ run.py manage.py
isort app/ tests/ run.py manage.py
# Fix test failures manually

# 4. Commit and push
git add .
git commit -m "fix(ci): resolve build failures"
git push
```

## 💡 Pro Tips

1. **Run checks before pushing**: Save CI minutes
2. **Use draft PRs**: For work-in-progress
3. **Cache pip locally**: Faster local runs
4. **Keep PRs small**: Easier to debug failures
5. **Read error messages**: CI logs are detailed

## 📚 Resources

- [GitHub Actions Docs](https://docs.github.com/en/actions)
- [Black Documentation](https://black.readthedocs.io/)
- [pytest Documentation](https://docs.pytest.org/)
- [Codecov Documentation](https://docs.codecov.com/)

---

**Last Updated**: 2026-03-09
