"""Tests for the manifest-driven project generator."""

from __future__ import annotations

from pathlib import Path

from fastapi_forge.config import (
    AuthChoice,
    DatabaseChoice,
    ExtraFeature,
    ProjectConfig,
)
from fastapi_forge.generator import MANIFEST, get_active_groups


class TestGetActiveGroups:
    """Tests for manifest group selection logic."""

    def _config(
        self,
        tmp_path: Path,
        *,
        auth: AuthChoice = AuthChoice.JWT,
        extras: list[ExtraFeature] | None = None,
        tests: bool = True,
    ) -> ProjectConfig:
        return ProjectConfig(
            name="test-app",
            db=DatabaseChoice.POSTGRES,
            auth=auth,
            extras=extras or [],
            include_tests=tests,
            output_dir=tmp_path,
        )

    def test_minimal(self, tmp_path: Path) -> None:
        groups = get_active_groups(self._config(tmp_path, tests=False))
        assert groups == ["base"]

    def test_with_tests(self, tmp_path: Path) -> None:
        groups = get_active_groups(self._config(tmp_path))
        assert "base" in groups
        assert "tests_base" in groups

    def test_oauth_groups(self, tmp_path: Path) -> None:
        config = self._config(
            tmp_path, auth=AuthChoice.JWT_GOOGLE_OAUTH
        )
        groups = get_active_groups(config)
        assert "oauth" in groups
        assert "tests_oauth" in groups

    def test_stripe_groups(self, tmp_path: Path) -> None:
        config = self._config(
            tmp_path, extras=[ExtraFeature.STRIPE]
        )
        groups = get_active_groups(config)
        assert "stripe" in groups
        assert "tests_stripe" in groups

    def test_resend_groups(self, tmp_path: Path) -> None:
        config = self._config(
            tmp_path, extras=[ExtraFeature.RESEND]
        )
        groups = get_active_groups(config)
        assert "resend" in groups
        assert "tests_resend" in groups

    def test_background_tasks_group(self, tmp_path: Path) -> None:
        config = self._config(
            tmp_path, extras=[ExtraFeature.BACKGROUND_TASKS]
        )
        groups = get_active_groups(config)
        assert "background_tasks" in groups

    def test_docker_group(self, tmp_path: Path) -> None:
        config = self._config(
            tmp_path, extras=[ExtraFeature.DOCKER]
        )
        groups = get_active_groups(config)
        assert "docker" in groups

    def test_all_features(self, tmp_path: Path) -> None:
        config = self._config(
            tmp_path,
            auth=AuthChoice.JWT_GOOGLE_OAUTH,
            extras=list(ExtraFeature),
        )
        groups = get_active_groups(config)
        expected = [
            "base",
            "oauth",
            "stripe",
            "resend",
            "background_tasks",
            "docker",
            "tests_base",
            "tests_oauth",
            "tests_stripe",
            "tests_resend",
        ]
        assert groups == expected


class TestManifestIntegrity:
    """Tests that the manifest is well-formed."""

    def test_no_duplicate_destinations(self) -> None:
        """All output destinations must be unique across all groups."""
        all_destinations: list[str] = []
        for files in MANIFEST.values():
            for tf in files:
                all_destinations.append(tf.destination)

        duplicates = [
            d
            for d in all_destinations
            if all_destinations.count(d) > 1
        ]
        assert duplicates == [], f"Duplicate destinations: {set(duplicates)}"

    def test_all_templates_exist(self) -> None:
        """Every template file in the manifest must exist on disk."""
        import importlib.resources

        templates_dir = (
            importlib.resources.files("fastapi_forge") / "templates"
        )
        for group_name, files in MANIFEST.items():
            for tf in files:
                template_path = templates_dir / tf.source
                assert template_path.is_file(), (
                    f"Template '{tf.source}' in group '{group_name}' "
                    f"does not exist"
                )
