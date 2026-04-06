"""Interactive prompt flows using questionary."""

from __future__ import annotations

import re

import questionary
from questionary import Choice

from fastapi_forge.config import AuthChoice, DatabaseChoice, ExtraFeature
from fastapi_forge.constants import PROJECT_NAME_PATTERN, RESERVED_NAMES
from fastapi_forge.validators import validate_project_name


def prompt_project_name(default: str | None = None) -> str:
    """Prompt for a valid project name."""
    name = questionary.text(
        "Project name:",
        default=default or "",
        validate=lambda val: (
            True
            if _is_valid_name(val)
            else (
                "Must start with a lowercase letter; "
                "only lowercase letters, digits, "
                "and hyphens allowed."
            )
        ),
    ).unsafe_ask()
    return validate_project_name(name)


def prompt_database() -> DatabaseChoice:
    """Prompt for database choice."""
    result = questionary.select(
        "Database:",
        choices=[
            Choice(
                "PostgreSQL (asyncpg + Alembic)",
                value=DatabaseChoice.POSTGRES,
            ),
            Choice(
                "SQLite (aiosqlite + Alembic)",
                value=DatabaseChoice.SQLITE,
            ),
        ],
    ).unsafe_ask()
    return result  # type: ignore[return-value]


def prompt_auth() -> AuthChoice:
    """Prompt for auth strategy."""
    result = questionary.select(
        "Authentication:",
        choices=[
            Choice(
                "JWT (access + refresh tokens)",
                value=AuthChoice.JWT,
            ),
            Choice(
                "JWT + Google OAuth",
                value=AuthChoice.JWT_GOOGLE_OAUTH,
            ),
        ],
    ).unsafe_ask()
    return result  # type: ignore[return-value]


def prompt_extras() -> list[ExtraFeature]:
    """Prompt for optional features via multi-select checkbox."""
    result = questionary.checkbox(
        "Extras (space to select, enter to confirm):",
        choices=[
            Choice("Stripe billing", value=ExtraFeature.STRIPE),
            Choice("Resend email", value=ExtraFeature.RESEND),
            Choice(
                "Background tasks",
                value=ExtraFeature.BACKGROUND_TASKS,
            ),
            Choice("Docker config", value=ExtraFeature.DOCKER),
        ],
    ).unsafe_ask()
    return result  # type: ignore[return-value]


def prompt_tests() -> bool:
    """Prompt whether to include test scaffolding."""
    return questionary.confirm(
        "Include test scaffolding?",
        default=True,
    ).unsafe_ask()  # type: ignore[return-value]


def _is_valid_name(name: str) -> bool:
    """Quick validation for the interactive prompt validator."""
    if not name:
        return False
    if not re.match(PROJECT_NAME_PATTERN, name):
        return False
    return name not in RESERVED_NAMES
