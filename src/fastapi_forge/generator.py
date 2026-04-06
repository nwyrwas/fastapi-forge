"""Manifest-driven project generator using Jinja2 templates."""

from __future__ import annotations

import contextlib
import shutil
import subprocess
from dataclasses import dataclass
from typing import TYPE_CHECKING

import jinja2
from rich.console import Console

from fastapi_forge.exceptions import (
    FastAPIForgeError,
    GenerationError,
    TemplateRenderError,
)

if TYPE_CHECKING:
    from pathlib import Path

    from fastapi_forge.config import ProjectConfig

console = Console()


@dataclass(frozen=True)
class TemplateFile:
    """Maps a template source path to its output destination."""

    source: str
    destination: str


# --- Manifest: maps group names to template files ---

_TF = TemplateFile

MANIFEST: dict[str, list[TemplateFile]] = {
    "base": [
        # Root files
        _TF("base/pyproject.toml.j2", "pyproject.toml"),
        _TF("base/requirements.txt.j2", "requirements.txt"),
        _TF("base/dot_env_example.j2", ".env.example"),
        _TF("base/dot_gitignore.j2", ".gitignore"),
        _TF("base/README.md.j2", "README.md"),
        # Alembic
        _TF("base/alembic.ini.j2", "alembic.ini"),
        _TF("base/alembic/env.py.j2", "alembic/env.py"),
        _TF(
            "base/alembic/script.py.mako.j2",
            "alembic/script.py.mako",
        ),
        _TF(
            "base/alembic/versions/dot_gitkeep.j2",
            "alembic/versions/.gitkeep",
        ),
        # App package
        _TF("base/app/__init__.py.j2", "app/__init__.py"),
        _TF("base/app/main.py.j2", "app/main.py"),
        _TF("base/app/config.py.j2", "app/config.py"),
        _TF("base/app/database.py.j2", "app/database.py"),
        _TF("base/app/dependencies.py.j2", "app/dependencies.py"),
        _TF("base/app/exceptions.py.j2", "app/exceptions.py"),
        _TF("base/app/middleware.py.j2", "app/middleware.py"),
        # Models
        _TF(
            "base/app/models/__init__.py.j2",
            "app/models/__init__.py",
        ),
        _TF("base/app/models/base.py.j2", "app/models/base.py"),
        _TF("base/app/models/user.py.j2", "app/models/user.py"),
        # Schemas
        _TF(
            "base/app/schemas/__init__.py.j2",
            "app/schemas/__init__.py",
        ),
        _TF("base/app/schemas/common.py.j2", "app/schemas/common.py"),
        _TF("base/app/schemas/user.py.j2", "app/schemas/user.py"),
        # Services
        _TF(
            "base/app/services/__init__.py.j2",
            "app/services/__init__.py",
        ),
        _TF("base/app/services/auth.py.j2", "app/services/auth.py"),
        _TF("base/app/services/user.py.j2", "app/services/user.py"),
        # API
        _TF("base/app/api/__init__.py.j2", "app/api/__init__.py"),
        _TF(
            "base/app/api/v1/__init__.py.j2",
            "app/api/v1/__init__.py",
        ),
        _TF("base/app/api/v1/router.py.j2", "app/api/v1/router.py"),
        _TF("base/app/api/v1/auth.py.j2", "app/api/v1/auth.py"),
        _TF("base/app/api/v1/users.py.j2", "app/api/v1/users.py"),
        # Core
        _TF("base/app/core/__init__.py.j2", "app/core/__init__.py"),
        _TF(
            "base/app/core/security.py.j2",
            "app/core/security.py",
        ),
        _TF(
            "base/app/core/pagination.py.j2",
            "app/core/pagination.py",
        ),
    ],
    "oauth": [
        _TF(
            "oauth/app/services/oauth.py.j2",
            "app/services/oauth.py",
        ),
        _TF(
            "oauth/app/schemas/oauth.py.j2",
            "app/schemas/oauth.py",
        ),
        _TF(
            "oauth/app/api/v1/oauth.py.j2",
            "app/api/v1/oauth.py",
        ),
    ],
    "stripe": [
        _TF(
            "stripe/app/models/customer.py.j2",
            "app/models/customer.py",
        ),
        _TF(
            "stripe/app/models/subscription.py.j2",
            "app/models/subscription.py",
        ),
        _TF(
            "stripe/app/schemas/stripe.py.j2",
            "app/schemas/stripe.py",
        ),
        _TF(
            "stripe/app/services/stripe.py.j2",
            "app/services/stripe.py",
        ),
        _TF(
            "stripe/app/api/v1/stripe.py.j2",
            "app/api/v1/stripe.py",
        ),
    ],
    "resend": [
        _TF(
            "email/app/services/email.py.j2",
            "app/services/email.py",
        ),
        _TF(
            "email/app/email_templates/welcome.html.j2",
            "app/email_templates/welcome.html",
        ),
        _TF(
            "email/app/email_templates/password_reset.html.j2",
            "app/email_templates/password_reset.html",
        ),
        _TF(
            "email/app/email_templates/email_verification.html.j2",
            "app/email_templates/email_verification.html",
        ),
    ],
    "background_tasks": [
        _TF(
            "background_tasks/app/services/tasks.py.j2",
            "app/services/tasks.py",
        ),
    ],
    "docker": [
        _TF("docker/Dockerfile.j2", "Dockerfile"),
        _TF("docker/docker-compose.yml.j2", "docker-compose.yml"),
    ],
    "tests_base": [
        _TF("tests/__init__.py.j2", "tests/__init__.py"),
        _TF("tests/conftest.py.j2", "tests/conftest.py"),
        _TF("tests/test_health.py.j2", "tests/test_health.py"),
        _TF("tests/test_auth.py.j2", "tests/test_auth.py"),
        _TF("tests/test_users.py.j2", "tests/test_users.py"),
    ],
    "tests_oauth": [
        _TF("tests/test_oauth.py.j2", "tests/test_oauth.py"),
    ],
    "tests_stripe": [
        _TF("tests/test_stripe.py.j2", "tests/test_stripe.py"),
    ],
    "tests_resend": [
        _TF("tests/test_email.py.j2", "tests/test_email.py"),
    ],
}


def get_active_groups(config: ProjectConfig) -> list[str]:
    """Determine which manifest groups to render based on config."""
    groups = ["base"]

    if config.has_google_oauth:
        groups.append("oauth")
    if config.has_stripe:
        groups.append("stripe")
    if config.has_resend:
        groups.append("resend")
    if config.has_background_tasks:
        groups.append("background_tasks")
    if config.has_docker:
        groups.append("docker")

    if config.include_tests:
        groups.append("tests_base")
        if config.has_google_oauth:
            groups.append("tests_oauth")
        if config.has_stripe:
            groups.append("tests_stripe")
        if config.has_resend:
            groups.append("tests_resend")

    return groups


class ProjectGenerator:
    """Renders Jinja2 templates to create a new FastAPI project."""

    def __init__(self, config: ProjectConfig) -> None:
        self.config = config
        self.project_dir = config.project_dir
        self.context = config.to_template_context()

        self.env = jinja2.Environment(
            loader=jinja2.PackageLoader(
                "fastapi_forge", "templates"
            ),
            trim_blocks=True,
            lstrip_blocks=True,
            keep_trailing_newline=True,
            undefined=jinja2.StrictUndefined,
        )

    def generate(self) -> Path:
        """Generate the project. Returns the project directory."""
        active_groups = get_active_groups(self.config)
        files_to_render = self._collect_files(active_groups)

        console.print(
            f"[bold]Generating project "
            f"'[cyan]{self.config.name}[/cyan]'...[/bold]"
        )

        try:
            self.project_dir.mkdir(parents=True, exist_ok=True)
            self._render_files(files_to_render)
            self._git_init()
        except FastAPIForgeError:
            self._cleanup()
            raise
        except Exception as exc:
            self._cleanup()
            raise GenerationError(
                f"Project generation failed: {exc}"
            ) from exc

        return self.project_dir

    def _collect_files(
        self, groups: list[str]
    ) -> list[TemplateFile]:
        """Collect all template files from active groups."""
        files: list[TemplateFile] = []
        for group in groups:
            files.extend(MANIFEST[group])
        return files

    def _render_files(
        self, files: list[TemplateFile]
    ) -> None:
        """Render each template file to the project directory."""
        for template_file in files:
            self._render_single(template_file)

    def _render_single(self, template_file: TemplateFile) -> None:
        """Render a single template to disk."""
        output_path = self.project_dir / template_file.destination

        try:
            template = self.env.get_template(template_file.source)
            content = template.render(self.context)
        except jinja2.TemplateError as exc:
            raise TemplateRenderError(
                f"Failed to render '{template_file.source}': {exc}"
            ) from exc

        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(content, encoding="utf-8")

    def _git_init(self) -> None:
        """Initialize a git repository in the generated project."""
        with contextlib.suppress(
            subprocess.CalledProcessError, FileNotFoundError
        ):
            subprocess.run(
                ["git", "init", "--quiet"],
                cwd=self.project_dir,
                capture_output=True,
                check=True,
            )

    def _cleanup(self) -> None:
        """Remove the partially generated project directory."""
        if self.project_dir.exists():
            shutil.rmtree(self.project_dir)
