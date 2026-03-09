# CI/CD Setup Checklist

Use this checklist to verify your CI/CD pipeline setup after pushing to GitHub.

## Pre-Push Verification

- [ ] All workflow files are in `.github/workflows/`
  - [ ] `ci.yml` exists
  - [ ] `e2e.yml` exists

- [ ] Configuration files are present
  - [ ] `.flake8` exists
  - [ ] `pyproject.toml` exists
  - [ ] `requirements-dev.txt` exists

- [ ] README.md updated
  - [ ] Badges added at the top (MarAlmagro)
  - [ ] Links to docs/ documentation
  - [x] GitHub username set to MarAlmagro

## Post-Push Verification

- [ ] Push changes to GitHub
  ```bash
  git add .
  git commit -m "ci: add GitHub Actions workflows for CI/CD"
  git push origin development
  ```

- [ ] Verify workflows appear in Actions tab
  - [ ] "CI" workflow exists
  - [ ] "E2E Tests" workflow exists

- [ ] Check first CI run
  - [ ] "Code Quality Checks" job runs
  - [ ] "Unit & Integration Tests" job runs for Python 3.10, 3.11, 3.12
  - [ ] "Security Scan" job runs
  - [ ] All jobs pass (green checkmarks)

## Optional Setup

### Codecov Integration
- [ ] Sign up at https://codecov.io
- [ ] Add repository to Codecov
- [ ] Get Codecov token
- [ ] Add `CODECOV_TOKEN` secret to GitHub repository
- [ ] Verify coverage badge shows in README

### Branch Protection
- [ ] Go to Settings → Branches → Add rule
- [ ] Configure for `main` branch:
  - [ ] Require status checks to pass
  - [ ] Select required checks: `lint`, `test`, `security`
  - [ ] Save changes

### E2E Tests
- [ ] Manually trigger E2E workflow from Actions tab
- [ ] Verify both jobs run:
  - [ ] Selenium E2E Tests
  - [ ] CSRF E2E Tests
- [ ] Check artifacts uploaded on any failures

## Verification Commands

Run these locally to ensure everything passes:

```bash
# Install dev dependencies
pip install -r requirements-dev.txt

# Code formatting (should not change files)
black --check app/ tests/ run.py manage.py

# Import sorting (should not change files)
isort --check-only app/ tests/ run.py manage.py

# Linting (should have no errors)
flake8 app/ tests/

# Security scan
bandit -r app/ -ll

# Tests (should all pass)
pytest tests/unit/ -v

# E2E tests (optional, requires more time)
pytest tests/selenium/ -v
```

## Troubleshooting

If any checks fail:

### Code Quality Issues
```bash
# Auto-fix formatting
black app/ tests/ run.py manage.py
isort app/ tests/ run.py manage.py

# Commit fixes
git add .
git commit -m "style: apply code formatting"
git push
```

### Test Failures
```bash
# Run failing tests locally
pytest tests/unit/ -v -k test_name

# Fix tests and commit
git add .
git commit -m "test: fix failing tests"
git push
```

### Security Warnings
- Review Bandit output
- Address high/medium severity issues
- Update vulnerable dependencies

## Success Criteria

✅ All checks pass:
- [ ] Code Quality Checks ✓
- [ ] Unit & Integration Tests (3.10) ✓
- [ ] Unit & Integration Tests (3.11) ✓
- [ ] Unit & Integration Tests (3.12) ✓
- [ ] Security Scan ✓

✅ Badges show in README:
- [ ] CI badge shows "passing"
- [ ] Python version badge shows "3.10+"
- [ ] Code style badge shows "black"

✅ Optional:
- [ ] Coverage badge shows percentage
- [ ] E2E tests pass when triggered

## Next Steps

Once all checks pass:

1. **Create Pull Request** to merge into `main`
2. **Verify PR checks** run automatically
3. **Test E2E workflow** by adding `e2e-test` label
4. **Merge PR** after all checks pass
5. **Configure branch protection** on `main`

## Maintenance

Regular tasks:

- **Weekly**: Check for security vulnerabilities with `safety check`
- **Monthly**: Update dependencies and re-run all tests
- **Per PR**: Review failed checks and fix before merging
- **Per release**: Trigger E2E tests to ensure quality

---

**Date Completed**: _________________

**Verified By**: _________________

**Notes**:
_________________________________________________________________
_________________________________________________________________
_________________________________________________________________
