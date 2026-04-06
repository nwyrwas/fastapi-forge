"""Constants and default values for FastAPI Forge."""

from __future__ import annotations

# Project name constraints
PROJECT_NAME_MAX_LENGTH = 64
PROJECT_NAME_PATTERN = r"^[a-z][a-z0-9-]*$"

# Names that would conflict with Python builtins or common packages
RESERVED_NAMES: frozenset[str] = frozenset({
    "app",
    "test",
    "tests",
    "src",
    "fastapi",
    "flask",
    "django",
    "python",
    "pip",
    "setup",
    "build",
    "dist",
    "venv",
    "env",
    "config",
    "settings",
    "main",
    "core",
    "api",
    "lib",
    "site-packages",
})
