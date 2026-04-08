<p align="center">
  <h1 align="center">⚡ FastAPI Forge</h1>
  <p align="center">
    <strong>Generate production-ready FastAPI projects with a single command.</strong>
  </p>
  <p align="center">
    <code>create-next-app</code>, but for FastAPI.
  </p>
</p>

<p align="center">
  <a href="https://github.com/nwyrwas/fastapi-forge/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License"></a>
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/python-3.11%2B-blue.svg" alt="Python 3.11+"></a>
  <a href="https://github.com/nwyrwas/fastapi-forge"><img src="https://img.shields.io/github/stars/nwyrwas/fastapi-forge?style=social" alt="GitHub Stars"></a>
</p>

---

## The Problem

Every time you start a new FastAPI project, you waste hours setting up the same things: database connections, auth, project structure, migrations, environment config, Docker, tests.

Django has `django-admin startproject`. Next.js has `create-next-app`. Rails has `rails new`.

**FastAPI has nothing.** Until now.

## The Solution

FastAPI Forge generates a complete, production-ready FastAPI project with your chosen features — in seconds, not hours.

```bash
pip install create-fastapi-app
fastapi-forge init
```

That's it. Answer a few prompts and you get a working project with async SQLAlchemy, Alembic migrations, JWT auth, proper project structure, tests, Docker config, and more.

## What You Get

Every generated project includes:

- **Async-first architecture** — asyncpg for PostgreSQL, aiosqlite for SQLite. FastAPI the way it was meant to be used.
- **Proper project structure** — thin endpoints, service layer for business logic, dependency injection, organized by domain.
- **Pydantic v2 schemas** — request/response validation with type safety throughout.
- **Alembic migrations** — pre-configured and ready to run. No manual setup.
- **JWT authentication** — access tokens (15min) + refresh tokens (7 days), bcrypt password hashing, httpOnly secure cookies.
- **Environment management** — pydantic-settings loading from `.env` with a documented `.env.example`.
- **API best practices** — CORS configuration, rate limiting (slowapi), request ID middleware, pagination, versioned routes (`/api/v1/`).
- **Security hardened** — no default secrets, Stripe webhook signature verification, OAuth CSRF state validation, input validation everywhere.
- **Test scaffolding** — pytest with async support, fixtures, and example tests for each feature.

## Optional Features

Choose what you need during setup:

| Feature | What You Get |
|---------|-------------|
| **Google OAuth** | Full OAuth flow — redirect, callback, token exchange, user creation on first login, CSRF state validation |
| **Stripe Billing** | Checkout sessions, customer portal redirect, webhook endpoint with signature verification, Customer + Subscription models |
| **Resend Email** | Email service wrapper + HTML templates for welcome, password reset, and email verification |
| **Background Tasks** | FastAPI BackgroundTasks scaffolding integrated into the service layer |
| **Docker** | Production Dockerfile + docker-compose.yml with PostgreSQL (healthcheck included) |
| **Tests** | pytest scaffolding with fixtures and example tests matching your selected features |

## Quick Start

### Install

```bash
pip install fastapi-forge
```

### Interactive Mode

```bash
fastapi-forge init
```

You'll be guided through prompts to choose your project name, database, auth strategy, and optional features.

### Non-Interactive Mode

Perfect for CI/CD or when you know exactly what you want:

```bash
fastapi-forge init \
  --name my-saas \
  --db postgres \
  --auth jwt_google_oauth \
  --extras stripe,resend,background_tasks,docker \
  --tests
```

### Run Your Generated Project

```bash
cd my-saas

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment config
cp .env.example .env
# Edit .env with your actual values

# Run database migrations
alembic upgrade head

# Start the server
uvicorn app.main:app --reload
```

Visit `http://localhost:8000/docs` to see your API documentation.

### Or With Docker

```bash
cd my-saas
cp .env.example .env
# Edit .env with your values
docker-compose up
```

Everything — app, database, migrations — starts with one command.

## CLI Reference

```
fastapi-forge init [OPTIONS]
```

| Flag | Description | Values | Default |
|------|-------------|--------|---------|
| `--name, -n` | Project name | lowercase, hyphens, digits | *(prompted)* |
| `--db` | Database backend | `postgres`, `sqlite` | *(prompted)* |
| `--auth` | Auth strategy | `jwt`, `jwt_google_oauth` | *(prompted)* |
| `--extras` | Optional features (comma-separated) | `stripe`, `resend`, `background_tasks`, `docker` | *(prompted)* |
| `--tests / --no-tests` | Include test scaffolding | | `--tests` |
| `--output-dir, -o` | Output directory | any valid path | current directory |
| `--version, -v` | Show version | | |

## Generated Project Structure

```
my-saas/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── endpoints/          # Route handlers (thin — call services)
│   │       └── dependencies.py     # Shared deps (auth, db session)
│   ├── core/
│   │   ├── config.py              # pydantic-settings (loads .env)
│   │   ├── security.py            # JWT creation, password hashing
│   │   └── exceptions.py          # Custom exception classes
│   ├── models/                    # SQLAlchemy async models
│   ├── schemas/                   # Pydantic v2 request/response schemas
│   ├── services/                  # Business logic lives here
│   ├── db/
│   │   ├── session.py             # Async engine + session factory
│   │   └── base.py                # Declarative base
│   └── main.py                    # App factory with middleware
├── alembic/                       # Database migrations
├── tests/                         # pytest with async fixtures
├── .env.example                   # All required vars documented
├── .gitignore
├── Dockerfile                     # (if Docker selected)
├── docker-compose.yml             # (if Docker selected)
├── pyproject.toml
├── requirements.txt               # Pinned dependencies
└── README.md
```

## Why FastAPI Forge?

**Other FastAPI scaffolding tools exist.** Here's why FastAPI Forge is different:

| | FastAPI Forge | Other Tools |
|---|---|---|
| **Auth** | Full JWT + refresh tokens + Google OAuth (working, not stubs) | Basic or TODO placeholders |
| **Payments** | Stripe with webhook verification, models, checkout | Not included |
| **Email** | Resend with HTML templates (welcome, reset, verify) | Not included |
| **Async** | Full async (asyncpg/aiosqlite) throughout | Often sync SQLAlchemy |
| **Security** | Rate limiting, CORS, CSRF, no hardcoded secrets | Varies |
| **Architecture** | Service layer pattern (testable business logic) | Flat or over-engineered |
| **Docker** | App + Postgres + healthchecks in one compose | App-only or none |

FastAPI Forge generates a **running application**, not a skeleton with TODOs.

## Requirements

- Python 3.11+
- That's it.

## Contributing

Contributions are welcome! Please check the [issues](https://github.com/nwyrwas/fastapi-forge/issues) for open tasks.

1. Fork the repository
2. Create a feature branch: `git checkout -b feat/my-feature`
3. Make your changes with tests
4. Run the test suite: `pytest`
5. Submit a pull request

## License

[MIT](LICENSE) — use it for anything.

## Author

Built by [Nick Wyrwas](https://github.com/nwyrwas) as part of the [Builds by Nick](https://youtube.com/@buildsbynick) project.

---

<p align="center">
  <strong>If FastAPI Forge saved you time, consider giving it a ⭐ on GitHub.</strong>
</p>