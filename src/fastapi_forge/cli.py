"""CLI entry point for FastAPI Forge."""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING, Annotated

import typer
from rich.console import Console

from fastapi_forge import __version__
from fastapi_forge.config import (
    AuthChoice,
    DatabaseChoice,
    ExtraFeature,
)
from fastapi_forge.exceptions import FastAPIForgeError
from fastapi_forge.validators import (
    validate_output_directory,
    validate_project_name,
)

if TYPE_CHECKING:
    from pathlib import Path

    from fastapi_forge.config import ProjectConfig

app = typer.Typer(
    name="fastapi-forge",
    help="Scaffold production-ready FastAPI projects.",
    no_args_is_help=True,
    rich_markup_mode="rich",
)
console = Console()


def _version_callback(value: bool) -> None:
    if value:
        console.print(f"fastapi-forge [bold]{__version__}[/bold]")
        raise typer.Exit()


@app.callback()
def main(
    version: Annotated[
        bool | None,
        typer.Option(
            "--version",
            "-v",
            help="Show version and exit.",
            callback=_version_callback,
            is_eager=True,
        ),
    ] = None,
) -> None:
    """FastAPI Forge — scaffold production-ready FastAPI projects."""


@app.command()
def init(
    name: Annotated[
        str | None,
        typer.Option(
            "--name", "-n",
            help="Project name (lowercase, hyphens, digits).",
        ),
    ] = None,
    db: Annotated[
        str | None,
        typer.Option("--db", help="Database: postgres or sqlite."),
    ] = None,
    auth: Annotated[
        str | None,
        typer.Option("--auth", help="Auth: jwt or jwt_google_oauth."),
    ] = None,
    extras: Annotated[
        str | None,
        typer.Option(
            "--extras",
            help="Comma-separated extras: stripe,resend,background_tasks,docker.",
        ),
    ] = None,
    tests: Annotated[
        bool,
        typer.Option(
            "--tests/--no-tests",
            help="Include test scaffolding.",
        ),
    ] = True,
    output_dir: Annotated[
        str | None,
        typer.Option(
            "--output-dir", "-o",
            help="Parent directory for project output.",
        ),
    ] = None,
) -> None:
    """Create a new FastAPI project with interactive prompts or flags."""
    from pathlib import Path

    try:
        config = _resolve_config(
            name=name,
            db=db,
            auth=auth,
            extras=extras,
            tests=tests,
            output_dir=Path(output_dir) if output_dir else None,
        )

        from fastapi_forge.generator import ProjectGenerator

        generator = ProjectGenerator(config)
        generator.generate()

        _print_success(config)

    except KeyboardInterrupt:
        console.print("\n[yellow]Aborted.[/yellow]")
        raise typer.Exit(1) from None
    except FastAPIForgeError as exc:
        console.print(f"[red]Error:[/red] {exc.message}")
        raise typer.Exit(1) from None


def _resolve_config(
    *,
    name: str | None,
    db: str | None,
    auth: str | None,
    extras: str | None,
    tests: bool,
    output_dir: Path | None,
) -> ProjectConfig:
    """Merge CLI flags with interactive prompts for missing values."""
    from pathlib import Path

    from fastapi_forge.config import ProjectConfig

    is_interactive = sys.stdin.isatty()

    if not is_interactive and (
        name is None or db is None or auth is None
    ):
        console.print(
            "[red]Error:[/red] Non-interactive mode requires "
            "--name, --db, and --auth flags.\n"
            "Run [bold]fastapi-forge init --help[/bold] for usage."
        )
        raise typer.Exit(1)

    from fastapi_forge.prompts import (
        prompt_auth,
        prompt_database,
        prompt_extras,
        prompt_project_name,
        prompt_tests,
    )

    resolved_name = (
        name if name is not None else prompt_project_name()
    )
    validate_project_name(resolved_name)

    resolved_db = (
        _parse_db(db) if db is not None else prompt_database()
    )
    resolved_auth = (
        _parse_auth(auth) if auth is not None else prompt_auth()
    )
    if not is_interactive:
        # Non-interactive: extras default to [], tests use flag value
        resolved_extras = _parse_extras(extras) if extras else []
        resolved_tests = tests
    else:
        resolved_extras = (
            _parse_extras(extras)
            if extras is not None
            else prompt_extras()
        )
        resolved_tests = (
            tests if name is not None else prompt_tests()
        )
    resolved_output = output_dir or Path.cwd()

    config = ProjectConfig(
        name=resolved_name,
        db=resolved_db,
        auth=resolved_auth,
        extras=resolved_extras,
        include_tests=resolved_tests,
        output_dir=resolved_output,
    )

    validate_output_directory(config.project_dir)

    return config


def _parse_db(value: str) -> DatabaseChoice:
    """Parse and validate database choice from CLI flag."""
    try:
        return DatabaseChoice(value)
    except ValueError:
        valid = ", ".join(e.value for e in DatabaseChoice)
        raise FastAPIForgeError(
            f"Invalid database choice: '{value}'. "
            f"Valid options: {valid}"
        ) from None


def _parse_auth(value: str) -> AuthChoice:
    """Parse and validate auth choice from CLI flag."""
    try:
        return AuthChoice(value)
    except ValueError:
        valid = ", ".join(e.value for e in AuthChoice)
        raise FastAPIForgeError(
            f"Invalid auth choice: '{value}'. "
            f"Valid options: {valid}"
        ) from None


def _parse_extras(value: str) -> list[ExtraFeature]:
    """Parse comma-separated extras string into list."""
    if not value or not value.strip():
        return []

    parsed: list[ExtraFeature] = []
    for item in value.split(","):
        item = item.strip()
        if not item:
            continue
        try:
            parsed.append(ExtraFeature(item))
        except ValueError:
            valid = ", ".join(e.value for e in ExtraFeature)
            raise FastAPIForgeError(
                f"Invalid extra: '{item}'. "
                f"Valid options: {valid}"
            ) from None
    return parsed


def _print_success(config: ProjectConfig) -> None:
    """Print post-generation success message with next steps."""
    console.print()
    console.print(
        f"[green bold]Project '{config.name}' "
        "created successfully![/green bold]"
    )
    console.print()
    console.print("[bold]Next steps:[/bold]")
    console.print(f"  cd {config.name}")
    console.print("  python -m venv .venv")
    console.print("  source .venv/bin/activate")
    console.print("  pip install -r requirements.txt")
    console.print("  cp .env.example .env  # fill in secrets")

    if config.db == DatabaseChoice.POSTGRES:
        console.print("  # Start PostgreSQL, then:")

    console.print("  alembic upgrade head")
    console.print("  uvicorn app.main:app --reload")
    console.print()

    if config.has_docker:
        console.print("[dim]Or with Docker:[/dim]")
        console.print("  docker-compose up --build")
        console.print()
