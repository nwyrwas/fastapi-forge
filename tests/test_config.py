"""Tests for ProjectConfig model."""

from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import ValidationError

from fastapi_forge.config import (
    AuthChoice,
    DatabaseChoice,
    ExtraFeature,
    ProjectConfig,
)


class TestProjectConfig:
    """Tests for ProjectConfig validation and properties."""

    def test_minimal_config(self, tmp_path: Path) -> None:
        config = ProjectConfig(
            name="my-app",
            db=DatabaseChoice.POSTGRES,
            auth=AuthChoice.JWT,
            output_dir=tmp_path,
        )
        assert config.name == "my-app"
        assert config.db == DatabaseChoice.POSTGRES
        assert config.auth == AuthChoice.JWT
        assert config.extras == []
        assert config.include_tests is True

    def test_full_config(self, tmp_path: Path) -> None:
        config = ProjectConfig(
            name="full-app",
            db=DatabaseChoice.POSTGRES,
            auth=AuthChoice.JWT_GOOGLE_OAUTH,
            extras=[
                ExtraFeature.STRIPE,
                ExtraFeature.RESEND,
                ExtraFeature.BACKGROUND_TASKS,
                ExtraFeature.DOCKER,
            ],
            include_tests=True,
            output_dir=tmp_path,
        )
        assert config.has_stripe is True
        assert config.has_resend is True
        assert config.has_background_tasks is True
        assert config.has_docker is True
        assert config.has_google_oauth is True

    def test_boolean_properties_default_false(self, tmp_path: Path) -> None:
        config = ProjectConfig(
            name="plain",
            db=DatabaseChoice.SQLITE,
            auth=AuthChoice.JWT,
            output_dir=tmp_path,
        )
        assert config.has_stripe is False
        assert config.has_resend is False
        assert config.has_background_tasks is False
        assert config.has_docker is False
        assert config.has_google_oauth is False

    def test_python_package_name(self, tmp_path: Path) -> None:
        config = ProjectConfig(
            name="my-cool-app",
            db=DatabaseChoice.POSTGRES,
            auth=AuthChoice.JWT,
            output_dir=tmp_path,
        )
        assert config.python_package_name == "my_cool_app"

    def test_project_dir(self, tmp_path: Path) -> None:
        config = ProjectConfig(
            name="my-app",
            db=DatabaseChoice.POSTGRES,
            auth=AuthChoice.JWT,
            output_dir=tmp_path,
        )
        assert config.project_dir == tmp_path / "my-app"

    def test_template_context(self, tmp_path: Path) -> None:
        config = ProjectConfig(
            name="ctx-app",
            db=DatabaseChoice.SQLITE,
            auth=AuthChoice.JWT_GOOGLE_OAUTH,
            extras=[ExtraFeature.STRIPE],
            output_dir=tmp_path,
        )
        ctx = config.to_template_context()
        assert ctx["project_name"] == "ctx-app"
        assert ctx["package_name"] == "ctx_app"
        assert ctx["db"] == "sqlite"
        assert ctx["auth"] == "jwt_google_oauth"
        assert ctx["has_stripe"] is True
        assert ctx["has_resend"] is False
        assert ctx["has_google_oauth"] is True

    def test_invalid_name_rejected(self, tmp_path: Path) -> None:
        with pytest.raises(ValidationError):
            ProjectConfig(
                name="INVALID",
                db=DatabaseChoice.POSTGRES,
                auth=AuthChoice.JWT,
                output_dir=tmp_path,
            )

    def test_invalid_db_rejected(self, tmp_path: Path) -> None:
        with pytest.raises(ValidationError):
            ProjectConfig(
                name="valid-name",
                db="mysql",  # type: ignore[arg-type]
                auth=AuthChoice.JWT,
                output_dir=tmp_path,
            )
