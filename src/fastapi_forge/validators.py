"""Input validation for FastAPI Forge CLI."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from fastapi_forge.constants import (
    PROJECT_NAME_MAX_LENGTH,
    PROJECT_NAME_PATTERN,
    RESERVED_NAMES,
)
from fastapi_forge.exceptions import (
    DirectoryExistsError,
    ProjectNameError,
)

if TYPE_CHECKING:
    from pathlib import Path


def validate_project_name(name: str) -> str:
    """Validate and return a project name."""
    if not name:
        raise ProjectNameError(
            "Project name cannot be empty. "
            "Use lowercase letters, digits, and hyphens "
            "(e.g., 'my-app')."
        )

    if len(name) > PROJECT_NAME_MAX_LENGTH:
        raise ProjectNameError(
            f"Project name must be {PROJECT_NAME_MAX_LENGTH} "
            f"characters or fewer. Got {len(name)} characters."
        )

    if not re.match(PROJECT_NAME_PATTERN, name):
        raise ProjectNameError(
            f"Invalid project name: '{name}'. "
            "Must start with a lowercase letter and contain "
            "only lowercase letters, digits, and hyphens "
            "(e.g., 'my-app')."
        )

    if name in RESERVED_NAMES:
        raise ProjectNameError(
            f"'{name}' is a reserved name and cannot be used "
            "as a project name. Please choose a different name."
        )

    return name


def validate_output_directory(project_dir: Path) -> Path:
    """Validate that the target directory is usable."""
    if project_dir.exists() and any(project_dir.iterdir()):
        raise DirectoryExistsError(
            f"Directory '{project_dir}' already exists and is "
            "not empty. Use --output-dir to specify a different "
            "location, or remove the existing directory."
        )

    return project_dir
