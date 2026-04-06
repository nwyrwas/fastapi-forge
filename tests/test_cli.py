"""CLI integration tests using Typer's CliRunner."""

from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from fastapi_forge import __version__
from fastapi_forge.cli import app


class TestVersion:
    """Test --version flag."""

    def test_version_flag(self, runner: CliRunner) -> None:
        result = runner.invoke(app, ["--version"])
        assert result.exit_code == 0
        assert __version__ in result.output

    def test_version_short_flag(self, runner: CliRunner) -> None:
        result = runner.invoke(app, ["-v"])
        assert result.exit_code == 0
        assert __version__ in result.output


class TestInit:
    """Test the init command."""

    def test_init_minimal_postgres(
        self, runner: CliRunner, tmp_output: Path
    ) -> None:
        result = runner.invoke(
            app,
            [
                "init",
                "--name", "test-app",
                "--db", "postgres",
                "--auth", "jwt",
                "--no-tests",
                "--output-dir", str(tmp_output),
            ],
        )
        assert result.exit_code == 0
        assert "created successfully" in result.output

        project_dir = tmp_output / "test-app"
        assert project_dir.exists()
        assert (project_dir / "app" / "main.py").exists()
        assert (project_dir / "pyproject.toml").exists()
        assert (project_dir / ".env.example").exists()
        assert (project_dir / "alembic.ini").exists()
        # No tests dir since --no-tests
        assert not (project_dir / "tests").exists()
        # No Docker since not in extras
        assert not (project_dir / "Dockerfile").exists()

    def test_init_minimal_sqlite(
        self, runner: CliRunner, tmp_output: Path
    ) -> None:
        result = runner.invoke(
            app,
            [
                "init",
                "--name", "sqlite-app",
                "--db", "sqlite",
                "--auth", "jwt",
                "--no-tests",
                "--output-dir", str(tmp_output),
            ],
        )
        assert result.exit_code == 0

        project_dir = tmp_output / "sqlite-app"
        req = (project_dir / "requirements.txt").read_text()
        assert "aiosqlite" in req
        assert "asyncpg" not in req

    def test_init_with_all_extras(
        self, runner: CliRunner, tmp_output: Path
    ) -> None:
        result = runner.invoke(
            app,
            [
                "init",
                "--name", "full-app",
                "--db", "postgres",
                "--auth", "jwt_google_oauth",
                "--extras", "stripe,resend,background_tasks,docker",
                "--tests",
                "--output-dir", str(tmp_output),
            ],
        )
        assert result.exit_code == 0

        project_dir = tmp_output / "full-app"
        # Feature-specific files exist
        assert (project_dir / "app" / "api" / "v1" / "oauth.py").exists()
        assert (project_dir / "app" / "api" / "v1" / "stripe.py").exists()
        assert (project_dir / "app" / "services" / "email.py").exists()
        assert (project_dir / "app" / "services" / "tasks.py").exists()
        assert (project_dir / "Dockerfile").exists()
        assert (project_dir / "docker-compose.yml").exists()
        # Test files exist
        assert (project_dir / "tests" / "test_auth.py").exists()
        assert (project_dir / "tests" / "test_oauth.py").exists()
        assert (project_dir / "tests" / "test_stripe.py").exists()

    def test_init_invalid_name(
        self, runner: CliRunner, tmp_output: Path
    ) -> None:
        result = runner.invoke(
            app,
            [
                "init",
                "--name", "INVALID",
                "--db", "postgres",
                "--auth", "jwt",
                "--output-dir", str(tmp_output),
            ],
        )
        assert result.exit_code == 1
        assert "Error" in result.output

    def test_init_invalid_db(
        self, runner: CliRunner, tmp_output: Path
    ) -> None:
        result = runner.invoke(
            app,
            [
                "init",
                "--name", "test-app",
                "--db", "mysql",
                "--auth", "jwt",
                "--output-dir", str(tmp_output),
            ],
        )
        assert result.exit_code == 1
        assert "Invalid database" in result.output

    def test_init_invalid_auth(
        self, runner: CliRunner, tmp_output: Path
    ) -> None:
        result = runner.invoke(
            app,
            [
                "init",
                "--name", "test-app",
                "--db", "postgres",
                "--auth", "basic",
                "--output-dir", str(tmp_output),
            ],
        )
        assert result.exit_code == 1
        assert "Invalid auth" in result.output

    def test_init_invalid_extra(
        self, runner: CliRunner, tmp_output: Path
    ) -> None:
        result = runner.invoke(
            app,
            [
                "init",
                "--name", "test-app",
                "--db", "postgres",
                "--auth", "jwt",
                "--extras", "invalid",
                "--output-dir", str(tmp_output),
            ],
        )
        assert result.exit_code == 1
        assert "Invalid extra" in result.output

    def test_init_existing_nonempty_dir(
        self, runner: CliRunner, tmp_output: Path
    ) -> None:
        # Create a non-empty directory
        existing = tmp_output / "exists"
        existing.mkdir()
        (existing / "file.txt").write_text("content")

        result = runner.invoke(
            app,
            [
                "init",
                "--name", "exists",
                "--db", "postgres",
                "--auth", "jwt",
                "--output-dir", str(tmp_output),
            ],
        )
        assert result.exit_code == 1
        assert "not empty" in result.output

    def test_init_empty_extras(
        self, runner: CliRunner, tmp_output: Path
    ) -> None:
        result = runner.invoke(
            app,
            [
                "init",
                "--name", "empty-extras",
                "--db", "postgres",
                "--auth", "jwt",
                "--extras", "",
                "--output-dir", str(tmp_output),
            ],
        )
        assert result.exit_code == 0

    def test_init_reserved_name(
        self, runner: CliRunner, tmp_output: Path
    ) -> None:
        result = runner.invoke(
            app,
            [
                "init",
                "--name", "fastapi",
                "--db", "postgres",
                "--auth", "jwt",
                "--output-dir", str(tmp_output),
            ],
        )
        assert result.exit_code == 1
        assert "reserved" in result.output
