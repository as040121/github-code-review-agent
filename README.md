# 🤖 GitHub Code Review Agent

> An AI-powered pull request reviewer built on Claude. It automatically detects security vulnerabilities, performance issues, and logic bugs in every PR — and posts structured inline comments directly on GitHub.

[![CI](https://github.com/YOUR_USERNAME/github-code-review-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/YOUR_USERNAME/github-code-review-agent/actions)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## ✨ What It Does

When a developer opens or updates a PR, this agent:

1. **Receives** the GitHub webhook event
2. **Fetches** the unified diff from the GitHub API
3. **Analyzes** the diff with Claude claude-sonnet-4-20250514 using chain-of-thought reasoning
4. **Posts** a structured review — inline comments on specific lines + an overall summary

### Example Review Output

```
🔴 SQL Injection  🔒
User input is directly interpolated into SQL query string.

💡 Suggestion: Use parameterised queries:
cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
```

### Issue Categories

| Emoji | Category | Examples |
|-------|----------|---------|
| 🔒 | Security | SQL injection, XSS, hardcoded secrets |
| ⚡ | Performance | N+1 queries, blocking I/O, missing indexes |
| 🐛 | Bug | Null pointer, off-by-one, race conditions |
| ✨ | Quality | DRY violations, naming, readability |
| 🏗️ | Architecture | Coupling, SRP violations, API design |

### Severity Levels

| Level | Meaning | Verdict |
|-------|---------|---------|
| 🔴 Critical | Security / data-loss risk | `REQUEST_CHANGES` |
| 🟠 Major | Likely to cause bugs | `REQUEST_CHANGES` |
| 🟡 Minor | Best-practice suggestion | `COMMENT` |
| 🔵 Info | Praise / observation | `COMMENT` |

---

## 🏗️ Architecture

```
GitHub PR Event
      │
      ▼
┌─────────────┐    webhook     ┌──────────────────┐
│   GitHub    │ ─────────────► │   Flask Server   │
│  (PR open)  │                │   (main.py)      │
└─────────────┘                └────────┬─────────┘
                                        │ verify HMAC
                                        ▼
                               ┌──────────────────┐
                               │  ReviewAgent     │
                               │                  │
                               │  1. fetch diff   │
                               │  2. chunk/trim   │
                               │  3. call Claude  │
                               │  4. parse JSON   │
                               │  5. post review  │
                               └────────┬─────────┘
                          ┌─────────────┴──────────────┐
                          ▼                             ▼
                 ┌────────────────┐          ┌─────────────────┐
                 │  Claude API    │          │   GitHub API    │
                 │ (claude-sonnet)│          │  (PR Reviews)   │
                 └────────────────┘          └─────────────────┘
```

---

## 🚀 Quick Start

### 1. Clone & Install

```bash
git clone https://github.com/YOUR_USERNAME/github-code-review-agent.git
cd github-code-review-agent
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env with your keys
```

Required variables:

| Variable | Where to get it |
|----------|----------------|
| `ANTHROPIC_API_KEY` | [console.anthropic.com](https://console.anthropic.com) |
| `GITHUB_TOKEN` | GitHub → Settings → Developer settings → Fine-grained tokens (needs `pull_requests: read/write`, `contents: read`) |
| `GITHUB_WEBHOOK_SECRET` | Any random string — used to verify webhook payloads |

### 3. Start the Server

```bash
python main.py
# Server running on http://0.0.0.0:8080
```

For production:
```bash
gunicorn main:app --workers 2 --bind 0.0.0.0:8080
```

### 4. Expose Locally (for testing)

```bash
# Install ngrok: https://ngrok.com
ngrok http 8080
# Copy the https URL, e.g. https://abc123.ngrok.io
```

### 5. Configure GitHub Webhook

1. Go to your repo → **Settings → Webhooks → Add webhook**
2. Payload URL: `https://your-ngrok-url.ngrok.io/webhook`
3. Content type: `application/json`
4. Secret: your `GITHUB_WEBHOOK_SECRET`
5. Events: select **Pull requests**
6. Save

Now open a PR and watch the review appear within seconds! 🎉

---

## 🖥️ CLI Usage (No Webhook Required)

You can trigger a manual review on any PR from the command line:

```bash
python review_cli.py --repo owner/repo --pr 42
```

This is great for:
- Testing your setup without a public webhook
- Reviewing old PRs retroactively
- CI/CD integration

---

## ⚙️ Configuration

All settings live in `.env`:

| Variable | Default | Description |
|----------|---------|-------------|
| `CLAUDE_MODEL` | `claude-sonnet-4-20250514` | Claude model to use |
| `MAX_DIFF_LINES` | `500` | Truncate diffs longer than this |
| `MAX_FILES_PER_REVIEW` | `20` | Skip reviews with too many files |
| `MIN_SEVERITY_TO_BLOCK` | `critical` | Minimum severity for `REQUEST_CHANGES` |

---

## 🧪 Running Tests

```bash
python -m pytest tests/ -v
```

```
tests/test_review_agent.py::TestReviewAgent::test_call_claude_returns_parsed_json PASSED
tests/test_review_agent.py::TestReviewAgent::test_truncate_diff PASSED
tests/test_review_agent.py::TestReviewAgent::test_format_review_body_contains_summary PASSED
tests/test_review_agent.py::TestReviewAgent::test_full_review_pipeline PASSED
tests/test_review_agent.py::TestReviewAgent::test_invalid_json_from_claude PASSED
```

---

## 📁 Project Structure

```
github-code-review-agent/
├── main.py                  # Flask webhook server
├── review_cli.py            # CLI for manual reviews
├── config.py                # Environment config
├── requirements.txt
├── .env.example
├── agent/
│   ├── review_agent.py      # Core agent logic
│   └── prompts.py           # Claude prompt templates
├── github_client/
│   └── client.py            # GitHub REST API wrapper
├── tests/
│   └── test_review_agent.py
└── .github/
    └── workflows/
        └── ci.yml           # GitHub Actions CI
```

---

## 🤝 Contributing

1. Fork the repo
2. Create a feature branch: `git checkout -b feat/my-feature`
3. Add tests for new behaviour
4. Open a PR — the agent will review it automatically 😄

---

## 📄 License

MIT © 2025
