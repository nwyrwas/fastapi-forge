"""Project configuration model — the single source of truth for generation."""

from __future__ import annotations

from enum import StrEnum
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from fastapi_forge.constants import PROJECT_NAME_MAX_LENGTH, PROJECT_NAME_PATTERN


class DatabaseChoice(StrEnum):
    """Supported database backends."""

    POSTGRES = "postgres"
    SQLITE = "sqlite"


class AuthChoice(StrEnum):
    """Supported authentication strategies."""

    JWT = "jwt"
    JWT_GOOGLE_OAUTH = "jwt_google_oauth"


class ExtraFeature(StrEnum):
    """Optional features that can be added to a generated project."""

    STRIPE = "stripe"
    RESEND = "resend"
    BACKGROUND_TASKS = "background_tasks"
    DOCKER = "docker"


class ProjectConfig(BaseModel):
    """Validated configuration that drives template rendering.

    This model validates all user input, provides boolean flags for
    manifest group selection, and produces the Jinja2 template context.
    """

    name: str = Field(
        ...,
        pattern=PROJECT_NAME_PATTERN,
        max_length=PROJECT_NAME_MAX_LENGTH,
        description="Project name (lowercase, hyphens, digits only)",
    )
    db: DatabaseChoice = Field(
        ...,
        description="Database backend",
    )
    auth: AuthChoice = Field(
        ...,
        description="Authentication strategy",
    )
    extras: list[ExtraFeature] = Field(
        default_factory=list,
        description="Optional features to include",
    )
    include_tests: bool = Field(
        default=True,
        description="Whether to generate test scaffolding",
    )
    output_dir: Path = Field(
        default_factory=Path.cwd,
        description="Parent directory for project output",
    )

    @property
    def python_package_name(self) -> str:
        """Convert project name to valid Python package name."""
        return self.name.replace("-", "_")

    @property
    def has_stripe(self) -> bool:
        return ExtraFeature.STRIPE in self.extras

    @property
    def has_resend(self) -> bool:
        return ExtraFeature.RESEND in self.extras

    @property
    def has_background_tasks(self) -> bool:
        return ExtraFeature.BACKGROUND_TASKS in self.extras

    @property
    def has_docker(self) -> bool:
        return ExtraFeature.DOCKER in self.extras

    @property
    def has_google_oauth(self) -> bool:
        return self.auth == AuthChoice.JWT_GOOGLE_OAUTH

    @property
    def project_dir(self) -> Path:
        """Full path to the project output directory."""
        return self.output_dir / self.name

    def to_template_context(self) -> dict[str, Any]:
        """Build the Jinja2 template rendering context."""
        return {
            "project_name": self.name,
            "package_name": self.python_package_name,
            "db": self.db.value,
            "auth": self.auth.value,
            "extras": [e.value for e in self.extras],
            "include_tests": self.include_tests,
            "has_stripe": self.has_stripe,
            "has_resend": self.has_resend,
            "has_background_tasks": self.has_background_tasks,
            "has_docker": self.has_docker,
            "has_google_oauth": self.has_google_oauth,
        }
