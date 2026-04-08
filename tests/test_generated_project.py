"""Integration tests: generate projects and validate them with ruff."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest
from typer.testing import CliRunner

from fastapi_forge.cli import app

runner = CliRunner()

# Matrix of configurations to test
CONFIGS = [
    pytest.param(
        "postgres", "jwt", [],
        id="postgres-jwt-minimal",
    ),
    pytest.param(
        "sqlite", "jwt", [],
        id="sqlite-jwt-minimal",
    ),
    pytest.param(
        "postgres", "jwt_google_oauth", [],
        id="postgres-oauth",
    ),
    pytest.param(
        "postgres", "jwt", ["stripe"],
        id="postgres-stripe",
    ),
    pytest.param(
        "postgres", "jwt", ["resend"],
        id="postgres-resend",
    ),
    pytest.param(
        "postgres", "jwt", ["background_tasks"],
        id="postgres-bg-tasks",
    ),
    pytest.param(
        "postgres", "jwt", ["docker"],
        id="postgres-docker",
    ),
    pytest.param(
        "postgres",
        "jwt_google_oauth",
        ["stripe", "resend", "background_tasks", "docker"],
        id="everything",
    ),
]


@pytest.mark.parametrize("db,auth,extras", CONFIGS)
def test_generated_project_ruff_clean(
    db: str,
    auth: str,
    extras: list[str],
    tmp_path: Path,
) -> None:
    """Generate a project and verify ruff reports no errors."""
    name = f"test-{db}-{auth}".replace("_", "-")
    args = [
        "init",
        "--name", name,
        "--db", db,
        "--auth", auth,
        "--tests",
        "--output-dir", str(tmp_path),
    ]
    if extras:
        args.extend(["--extras", ",".join(extras)])

    result = runner.invoke(app, args)
    assert result.exit_code == 0, f"Generation failed: {result.output}"

    project_dir = tmp_path / name

    # Run ruff check on generated code using the project's own config
    ruff_result = subprocess.run(
        [
            "ruff", "check",
            "--config", str(project_dir / "pyproject.toml"),
            str(project_dir / "app"),
            str(project_dir / "tests"),
        ],
        capture_output=True,
        text=True,
    )
    assert ruff_result.returncode == 0, (
        f"ruff errors in {name}:\n{ruff_result.stdout}"
    )


@pytest.mark.parametrize("db,auth,extras", CONFIGS)
def test_generated_project_files_correct(
    db: str,
    auth: str,
    extras: list[str],
    tmp_path: Path,
) -> None:
    """Verify correct files exist/don't exist for each config."""
    name = f"files-{db}-{auth}".replace("_", "-")
    args = [
        "init",
        "--name", name,
        "--db", db,
        "--auth", auth,
        "--tests",
        "--output-dir", str(tmp_path),
    ]
    if extras:
        args.extend(["--extras", ",".join(extras)])

    result = runner.invoke(app, args)
    assert result.exit_code == 0

    project_dir = tmp_path / name

    # Always present
    assert (project_dir / "app" / "main.py").exists()
    assert (project_dir / "app" / "config.py").exists()
    assert (project_dir / "app" / "database.py").exists()
    assert (project_dir / ".env.example").exists()
    assert (project_dir / "requirements.txt").exists()
    assert (project_dir / "pyproject.toml").exists()
    assert (project_dir / "alembic.ini").exists()
    assert (project_dir / "tests" / "conftest.py").exists()

    # Conditional: OAuth
    oauth_exists = auth == "jwt_google_oauth"
    assert (
        (project_dir / "app" / "api" / "v1" / "oauth.py").exists()
        == oauth_exists
    )
    assert (
        (project_dir / "app" / "services" / "oauth.py").exists()
        == oauth_exists
    )

    # Conditional: Stripe
    stripe_exists = "stripe" in extras
    assert (
        (project_dir / "app" / "models" / "customer.py").exists()
        == stripe_exists
    )
    assert (
        (project_dir / "app" / "api" / "v1" / "stripe.py").exists()
        == stripe_exists
    )

    # Conditional: Resend
    resend_exists = "resend" in extras
    assert (
        (project_dir / "app" / "services" / "email.py").exists()
        == resend_exists
    )

    # Conditional: Background tasks
    bg_exists = "background_tasks" in extras
    assert (
        (project_dir / "app" / "services" / "tasks.py").exists()
        == bg_exists
    )

    # Conditional: Docker
    docker_exists = "docker" in extras
    assert (project_dir / "Dockerfile").exists() == docker_exists
    assert (project_dir / "docker-compose.yml").exists() == docker_exists

    # Verify .env.example has correct variables
    env_content = (project_dir / ".env.example").read_text()
    assert "SECRET_KEY" in env_content
    assert "DATABASE_URL" in env_content
    assert "JWT_SECRET_KEY" in env_content

    if oauth_exists:
        assert "GOOGLE_CLIENT_ID" in env_content
    if stripe_exists:
        assert "STRIPE_SECRET_KEY" in env_content
    if resend_exists:
        assert "RESEND_API_KEY" in env_content

    # Verify requirements.txt has correct dependencies
    req_content = (project_dir / "requirements.txt").read_text()
    if db == "postgres":
        assert "asyncpg" in req_content
    else:
        assert "aiosqlite" in req_content
    if oauth_exists:
        assert "authlib" in req_content
    if stripe_exists:
        assert "stripe" in req_content
    if resend_exists:
        assert "resend" in req_content


class TestBugRegressions:
    """Regression tests for specific bugs found during manual testing."""

    def test_resend_version_exists_on_pypi(
        self, tmp_path: Path
    ) -> None:
        """Bug 1: resend version pin must reference a real PyPI release.

        resend==2.5.0 does not exist — the closest valid version is 2.5.1.
        """
        result = runner.invoke(app, [
            "init", "--name", "resend-check",
            "--db", "postgres", "--auth", "jwt",
            "--extras", "resend",
            "--output-dir", str(tmp_path),
        ])
        assert result.exit_code == 0

        req = (tmp_path / "resend-check" / "requirements.txt").read_text()
        # Must NOT contain the known-bad version
        assert "resend==2.5.0" not in req
        # Must contain a valid version (2.5.1+)
        assert "resend==" in req

    def test_docker_postgres_env_vars_in_settings_model(
        self, tmp_path: Path
    ) -> None:
        """Bug 2: Settings model must declare postgres_user/postgres_password
        when Docker+Postgres is enabled, so extra='forbid' doesn't reject them.
        """
        result = runner.invoke(app, [
            "init", "--name", "docker-env-check",
            "--db", "postgres", "--auth", "jwt",
            "--extras", "docker",
            "--output-dir", str(tmp_path),
        ])
        assert result.exit_code == 0

        config_py = (
            tmp_path / "docker-env-check" / "app" / "config.py"
        ).read_text()
        env_example = (
            tmp_path / "docker-env-check" / ".env.example"
        ).read_text()

        # Settings model must have the Docker Postgres fields
        assert "postgres_user" in config_py
        assert "postgres_password" in config_py

        # model_config must have extra=forbid
        assert '"forbid"' in config_py

        # .env.example must have the Docker Postgres vars
        assert "POSTGRES_USER" in env_example
        assert "POSTGRES_PASSWORD" in env_example

    def test_docker_postgres_env_vars_absent_without_docker(
        self, tmp_path: Path
    ) -> None:
        """Bug 2 complement: postgres_user/postgres_password should NOT
        appear when Docker is not enabled (they'd be unused clutter).
        """
        result = runner.invoke(app, [
            "init", "--name", "no-docker-check",
            "--db", "postgres", "--auth", "jwt",
            "--output-dir", str(tmp_path),
        ])
        assert result.exit_code == 0

        config_py = (
            tmp_path / "no-docker-check" / "app" / "config.py"
        ).read_text()
        env_example = (
            tmp_path / "no-docker-check" / ".env.example"
        ).read_text()

        assert "postgres_user" not in config_py
        assert "postgres_password" not in config_py
        assert "POSTGRES_USER" not in env_example
        assert "POSTGRES_PASSWORD" not in env_example

    def test_pypi_distribution_name(self) -> None:
        """Bug 3: PyPI distribution name must be 'create-fastapi-app',
        not 'fastapi-forge' (which is taken by another project).
        """
        import importlib.metadata

        meta = importlib.metadata.metadata("create-fastapi-app")
        assert meta["Name"] == "create-fastapi-app"

    def test_cli_entrypoint_unchanged(self) -> None:
        """Bug 3 complement: CLI command must still be 'fastapi-forge'
        even though the PyPI name changed to 'create-fastapi-app'.
        """
        result = runner.invoke(app, ["--version"])
        assert result.exit_code == 0
        assert "fastapi-forge" in result.output
