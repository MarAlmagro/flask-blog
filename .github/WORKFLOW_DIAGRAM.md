# CI/CD Workflow Diagram

## Overview Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                    Developer Workflow                            │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │  Local Changes  │
                    └─────────────────┘
                              │
                              ▼
              ┌───────────────────────────────┐
              │  Optional: Run Checks Locally │
              │  - black --check              │
              │  - isort --check-only         │
              │  - flake8                     │
              │  - pytest tests/unit/         │
              └───────────────────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │  Git Commit     │
                    └─────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │  Git Push       │
                    └─────────────────┘
                              │
                              ▼
        ┌─────────────────────────────────────┐
        │      GitHub Repository              │
        └─────────────────────────────────────┘
                              │
                    ┌─────────┴─────────┐
                    │                   │
                    ▼                   ▼
         ┌──────────────────┐  ┌──────────────────┐
         │   CI Workflow    │  │  E2E Workflow    │
         │   (~3 minutes)   │  │  (~8 minutes)    │
         └──────────────────┘  └──────────────────┘
```

## CI Workflow (ci.yml) - Detailed

```
Trigger: Push to main/development OR Pull Request
│
├─── Job 1: Code Quality Checks (Python 3.10)
│    ├─ Checkout code
│    ├─ Setup Python 3.10
│    ├─ Install: black, isort, flake8
│    ├─ Run: black --check
│    ├─ Run: isort --check-only
│    └─ Run: flake8
│         │
│         ├─ ✅ Pass → Continue
│         └─ ❌ Fail → Block merge
│
├─── Job 2: Unit & Integration Tests (Matrix)
│    │
│    ├─ Python 3.10
│    │  ├─ Checkout code
│    │  ├─ Setup Python 3.10
│    │  ├─ Install dependencies
│    │  ├─ Run: pytest tests/unit/ --cov
│    │  └─ Upload coverage to Codecov ✓
│    │
│    ├─ Python 3.11
│    │  ├─ Checkout code
│    │  ├─ Setup Python 3.11
│    │  ├─ Install dependencies
│    │  └─ Run: pytest tests/unit/ --cov
│    │
│    └─ Python 3.12
│       ├─ Checkout code
│       ├─ Setup Python 3.12
│       ├─ Install dependencies
│       └─ Run: pytest tests/unit/ --cov
│            │
│            ├─ ✅ All pass → Continue
│            └─ ❌ Any fail → Block merge
│
└─── Job 3: Security Scan (Python 3.10)
     ├─ Checkout code
     ├─ Setup Python 3.10
     ├─ Install: bandit, safety
     ├─ Run: bandit -r app/ -ll
     └─ Run: safety check
          │
          ├─ ✅ Pass → Continue
          └─ ⚠️  Warnings → Informational only

═══════════════════════════════════════════════════
Final Status:
✅ All jobs pass → PR can be merged
❌ Any job fails → PR blocked, fix required
```

## E2E Workflow (e2e.yml) - Detailed

```
Triggers:
├─ Manual: Actions → E2E Tests → Run workflow
├─ Label: PR labeled with 'e2e-test'
└─ Push: Push to 'main' branch

│
├─── Job 1: Selenium E2E Tests
│    ├─ Checkout code
│    ├─ Setup Python 3.10
│    ├─ Install dependencies
│    ├─ Setup Chrome (stable)
│    ├─ Setup ChromeDriver
│    ├─ Verify: chrome --version, chromedriver --version
│    ├─ Run: pytest tests/selenium/ -v
│    │    │
│    │    ├─ ✅ All pass
│    │    │    └─ No artifacts uploaded
│    │    │
│    │    └─ ❌ Any fail
│    │         ├─ Upload screenshots (retention: 7 days)
│    │         └─ Upload logs (retention: 7 days)
│    │
│    └─ Timeout: 15 minutes
│
└─── Job 2: CSRF E2E Tests
     ├─ Checkout code
     ├─ Setup Python 3.10
     ├─ Install dependencies
     ├─ Setup Chrome (stable)
     ├─ Setup ChromeDriver
     ├─ Set env: CSRF_TEST=1
     ├─ Run: pytest tests/selenium/test_csrf.py -v
     │    │
     │    ├─ ✅ All pass
     │    │    └─ No artifacts uploaded
     │    │
     │    └─ ❌ Any fail
     │         └─ Upload screenshots (retention: 7 days)
     │
     └─ Timeout: 10 minutes

═══════════════════════════════════════════════════
Final Status:
✅ All E2E tests pass → Confidence in deployment
❌ Any E2E fails → Review screenshots/logs
```

## Parallel Execution Diagram

```
Time →

0:00  ┌──────────────────────────────────────────────┐
      │         GitHub Actions Triggered              │
      └──────────────────────────────────────────────┘
                           │
0:10  ┌────────────────────┼────────────────────┐
      │                    │                    │
      ▼                    ▼                    ▼
   ┌─────────┐      ┌──────────┐      ┌──────────┐
   │  Lint   │      │ Test 3.10│      │ Security │
   │ (3.10)  │      │          │      │  (3.10)  │
   └─────────┘      └──────────┘      └──────────┘
      │                    │                    │
      │             ┌──────┼──────┐            │
      │             │             │            │
      │             ▼             ▼            │
      │      ┌──────────┐  ┌──────────┐       │
      │      │ Test 3.11│  │ Test 3.12│       │
      │      └──────────┘  └──────────┘       │
      │             │             │            │
2:30  └─────────────┴─────────────┴────────────┘
                           │
                           ▼
                    ┌─────────────┐
                    │ All Complete│
                    └─────────────┘

Total Time: ~2-3 minutes (parallel execution)
Sequential Time: ~6-8 minutes (if run serially)
Time Saved: ~4-5 minutes per run
```

## Pull Request Flow

```
Developer                    GitHub                    CI/CD
    │                          │                         │
    │  1. Create PR            │                         │
    ├─────────────────────────>│                         │
    │                          │                         │
    │                          │  2. Trigger CI          │
    │                          ├────────────────────────>│
    │                          │                         │
    │                          │  3. Run jobs            │
    │                          │<────────────────────────┤
    │                          │                         │
    │  4. View status          │                         │
    │<─────────────────────────┤                         │
    │                          │                         │
    │  5. Make changes         │                         │
    ├─────────────────────────>│                         │
    │                          │                         │
    │                          │  6. Re-trigger CI       │
    │                          ├────────────────────────>│
    │                          │                         │
    │                          │  7. All checks pass ✓   │
    │                          │<────────────────────────┤
    │                          │                         │
    │  8. Merge PR ✓           │                         │
    ├─────────────────────────>│                         │
    │                          │                         │
    │                          │  9. Trigger on main     │
    │                          ├────────────────────────>│
    │                          │                         │
    │                          │  10. Run CI + E2E       │
    │                          │<────────────────────────┤
```

## Status Check Flow

```
┌─────────────────────────────────────────────────┐
│              Pull Request View                   │
├─────────────────────────────────────────────────┤
│                                                  │
│  Conversation  Commits  Checks  Files changed   │
│                                                  │
│  ┌────────────────────────────────────────┐    │
│  │ All checks have passed                 │    │
│  │                                         │    │
│  │ ✓ Code Quality Checks                  │    │
│  │   └─ Completed in 45s                  │    │
│  │                                         │    │
│  │ ✓ Unit & Integration Tests (3.10)      │    │
│  │   └─ Completed in 1m 30s               │    │
│  │                                         │    │
│  │ ✓ Unit & Integration Tests (3.11)      │    │
│  │   └─ Completed in 1m 28s               │    │
│  │                                         │    │
│  │ ✓ Unit & Integration Tests (3.12)      │    │
│  │   └─ Completed in 1m 32s               │    │
│  │                                         │    │
│  │ ✓ Security Scan                        │    │
│  │   └─ Completed in 1m 15s               │    │
│  │                                         │    │
│  │ ⚠ codecov/patch                        │    │
│  │   └─ Coverage decreased by 0.5%        │    │
│  └────────────────────────────────────────┘    │
│                                                  │
│  [Merge pull request] ▼                         │
│                                                  │
└─────────────────────────────────────────────────┘
```

## Artifact Upload Flow (E2E Failures)

```
E2E Test Failure Detected
         │
         ▼
┌─────────────────────┐
│ Capture Screenshots │
│ - Before failure    │
│ - At failure point  │
│ - After cleanup     │
└─────────────────────┘
         │
         ▼
┌─────────────────────┐
│  Collect Logs       │
│ - Flask app logs    │
│ - Selenium logs     │
│ - ChromeDriver logs │
└─────────────────────┘
         │
         ▼
┌─────────────────────┐
│ Upload as Artifacts │
│ - selenium-screenshots/
│ - test-logs/        │
│ Retention: 7 days   │
└─────────────────────┘
         │
         ▼
┌─────────────────────┐
│ Available in UI     │
│ - Actions tab       │
│ - Download button   │
│ - Zipped files      │
└─────────────────────┘
```

## Decision Tree: When Does E2E Run?

```
              Event Occurs
                   │
        ┌──────────┼──────────┐
        │          │           │
        ▼          ▼           ▼
   Push to    PR created   Manual
    main                   trigger
        │          │           │
        │          ▼           │
        │    Has 'e2e-test'    │
        │       label?         │
        │          │           │
        │      ┌───┴───┐      │
        │      │       │      │
        │     Yes     No      │
        │      │       │      │
        ▼      ▼       ▼      ▼
      ┌─────────────────────────┐
      │   Run E2E Workflow      │
      └─────────────────────────┘
             Don't run

Legend:
✓ = E2E runs
✗ = E2E doesn't run
```

## Coverage Flow

```
Unit Tests Run
      │
      ▼
Generate Coverage
      │
      ├─ coverage.xml (for Codecov)
      ├─ htmlcov/ (for local viewing)
      └─ Terminal output
      │
      ▼
Upload to Codecov (Python 3.10 only)
      │
      ├─ Success
      │  └─ Badge updates in README
      │
      └─ Failure (token missing)
         └─ Continue anyway (non-blocking)
```

---

**Visual Legend:**

- `│` `├─` `└─` : Flowchart connectors
- `✅` : Success/Pass
- `❌` : Failure/Block
- `⚠️` : Warning/Informational
- `▼` : Flow direction
- `┌─┐` `└─┘` : Process boxes

**Key Timing:**
- CI Workflow: ~2-3 minutes (parallel)
- E2E Workflow: ~5-8 minutes (sequential)
- Total for PR merge: ~11 minutes (both workflows)
