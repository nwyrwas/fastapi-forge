"""Tests for project name and directory validators."""

from __future__ import annotations

from pathlib import Path

import pytest

from fastapi_forge.exceptions import DirectoryExistsError, ProjectNameError
from fastapi_forge.validators import validate_output_directory, validate_project_name


class TestValidateProjectName:
    """Tests for validate_project_name()."""

    def test_valid_names(self) -> None:
        assert validate_project_name("my-app") == "my-app"
        assert validate_project_name("a") == "a"
        assert validate_project_name("app123") == "app123"
        assert validate_project_name("my-cool-api") == "my-cool-api"

    def test_empty_name(self) -> None:
        with pytest.raises(ProjectNameError, match="cannot be empty"):
            validate_project_name("")

    def test_too_long(self) -> None:
        with pytest.raises(ProjectNameError, match="64 characters"):
            validate_project_name("a" * 65)

    def test_uppercase_rejected(self) -> None:
        with pytest.raises(ProjectNameError, match="lowercase"):
            validate_project_name("MyApp")

    def test_spaces_rejected(self) -> None:
        with pytest.raises(ProjectNameError, match="lowercase"):
            validate_project_name("my app")

    def test_starts_with_digit(self) -> None:
        with pytest.raises(ProjectNameError, match="Must start"):
            validate_project_name("1app")

    def test_starts_with_hyphen(self) -> None:
        with pytest.raises(ProjectNameError, match="Must start"):
            validate_project_name("-app")

    def test_special_characters(self) -> None:
        with pytest.raises(ProjectNameError, match="lowercase"):
            validate_project_name("my_app")

    def test_reserved_name(self) -> None:
        with pytest.raises(ProjectNameError, match="reserved"):
            validate_project_name("fastapi")

    def test_reserved_names_list(self) -> None:
        for name in ["python", "pip", "test", "app", "config"]:
            with pytest.raises(ProjectNameError, match="reserved"):
                validate_project_name(name)


class TestValidateOutputDirectory:
    """Tests for validate_output_directory()."""

    def test_nonexistent_dir(self, tmp_path: Path) -> None:
        target = tmp_path / "new-project"
        result = validate_output_directory(target)
        assert result == target

    def test_empty_dir(self, tmp_path: Path) -> None:
        target = tmp_path / "empty-dir"
        target.mkdir()
        result = validate_output_directory(target)
        assert result == target

    def test_nonempty_dir(self, tmp_path: Path) -> None:
        target = tmp_path / "existing"
        target.mkdir()
        (target / "file.txt").write_text("content")
        with pytest.raises(DirectoryExistsError, match="not empty"):
            validate_output_directory(target)
