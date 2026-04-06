"""Custom exceptions for FastAPI Forge CLI."""

from __future__ import annotations


class FastAPIForgeError(Exception):
    """Base exception for all FastAPI Forge errors."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class ProjectNameError(FastAPIForgeError):
    """Raised when a project name is invalid."""


class DirectoryExistsError(FastAPIForgeError):
    """Raised when the target directory already exists and is non-empty."""


class GenerationError(FastAPIForgeError):
    """Raised when project generation fails."""


class TemplateRenderError(FastAPIForgeError):
    """Raised when a Jinja2 template fails to render."""
