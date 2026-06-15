# Contributing Guide

Thank you for helping improve this project! Please read this guide before opening an issue or pull request.

## Table of Contents

- [Development Setup](#development-setup)
- [Code Style](#code-style)
- [Running Tests](#running-tests)
- [Submitting Changes](#submitting-changes)
- [Commit Messages](#commit-messages)

---

## Development Setup

```bash
git clone <repo-url>
cd telegram-ai-bot

python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

pip install -r requirements.txt
pip install -r requirements-dev.txt

cp .env.example .env
# Fill in your credentials
```

## Code Style

- **Python 3.11+** with full type hints on all functions
- Formatted with **black** (line length 100)
- Imports sorted with **isort**
- Linted with **ruff**
- No blocking calls — use `async/await` everywhere

Run formatting before committing:

```bash
black .
isort .
ruff check .
```

## Running Tests

```bash
pytest tests/ -v
```

Tests use an in-memory SQLite database — no real Telegram or Anthropic credentials needed.

## Submitting Changes

1. Fork the repo and create a branch from `main`:
   ```bash
   git checkout -b feat/your-feature-name
   ```
2. Make your changes and add tests where applicable.
3. Ensure `black`, `isort`, `ruff`, and `pytest` all pass.
4. Open a Pull Request using the provided template.
5. A maintainer will review within a few days.

**Branch naming:**

| Prefix | Use for |
|---|---|
| `feat/` | New features |
| `fix/` | Bug fixes |
| `docs/` | Documentation only |
| `refactor/` | Code cleanup, no behaviour change |
| `ci/` | CI/CD changes |

## Commit Messages

Follow [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: add voice message transcription
fix: handle Telegram flood control error
docs: update setup instructions
refactor: extract message chunking to helper
```

Use the imperative mood, keep the subject under 72 characters, and don't end it with a period.
