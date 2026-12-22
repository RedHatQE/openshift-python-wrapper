"""Tests for existing CLI functionality to ensure refactoring doesn't break anything."""

import builtins
import importlib
import json
import sys
from typing import Any
from unittest.mock import patch

import pytest
from click.testing import CliRunner

from class_generator.cli import main
from class_generator.core.schema import ResourceNotFoundError


class TestCLIFunctionality:
    """Test CLI commands and options."""

    def test_coverage_report_console_format(self):
        """Test --coverage-report with console output format."""
        runner = CliRunner()

        with patch("class_generator.core.discovery.discover_cluster_resources") as mock_discover:
            with patch("class_generator.cli.analyze_coverage") as mock_analyze:
                with patch("class_generator.cli.generate_report") as mock_report:
                    # Mock discovery results
                    mock_discover.return_value = {"v1": ["Pod", "Service"]}

                    # Mock coverage analysis
                    mock_analyze.return_value = {
                        "missing_resources": [],
                        "extra_resources": [],
                        "coverage_stats": {
                            "total_discovered": 2,
                            "total_implemented": 2,
                            "coverage_percentage": 100.0,
                            "missing_count": 0,
                            "extra_count": 0,
                        },
                    }

                    # Console format returns None
                    mock_report.return_value = None

                    result = runner.invoke(cli=main, args=["--coverage-report"])

                    assert result.exit_code == 0
                    # Verify correct parameter names are used
                    mock_report.assert_called_with(
                        coverage_data=mock_analyze.return_value,  # Not coverage_analysis!
                        output_format=None,  # Not "console"!
                    )

    def test_coverage_report_json_format(self):
        """Test --coverage-report with JSON output format."""
        runner = CliRunner()

        with patch("class_generator.core.discovery.discover_cluster_resources") as mock_discover:
            with patch("class_generator.cli.analyze_coverage") as mock_analyze:
                with patch("class_generator.cli.generate_report") as mock_report:
                    # Mock discovery results
                    mock_discover.return_value = {"v1": ["Pod", "Service"]}

                    # Mock coverage analysis
                    coverage_data = {
                        "missing_resources": [],
                        "extra_resources": [],
                        "coverage_stats": {"total_discovered": 2, "total_implemented": 2, "coverage_percentage": 100.0},
                    }
                    mock_analyze.return_value = coverage_data

                    # JSON format returns string
                    mock_report.return_value = json.dumps(coverage_data, indent=2)

                    result = runner.invoke(cli=main, args=["--coverage-report", "--json"])

                    assert result.exit_code == 0
                    mock_report.assert_called_with(coverage_data=mock_analyze.return_value, output_format="json")
                    # JSON output should be printed
                    assert json.loads(result.output)

    def test_discover_missing(self):
        """Test --discover-missing functionality."""
        runner = CliRunner()

        with patch("class_generator.core.discovery.discover_cluster_resources") as mock_discover:
            with patch("class_generator.cli.analyze_coverage") as mock_analyze:
                with patch("class_generator.cli.generate_report") as mock_report:
                    mock_discover.return_value = {"v1": ["Pod", "Service", "ConfigMap"]}
                    mock_analyze.return_value = {
                        "missing_resources": ["ConfigMap"],
                        "extra_resources": [],
                        "coverage_stats": {"coverage_percentage": 66.7},
                    }
                    mock_report.return_value = None

                    result = runner.invoke(cli=main, args=["--discover-missing"])

                    assert result.exit_code == 0
                    # Discover should not be called anymore since we use schema
                    assert not mock_discover.called
                    assert mock_analyze.called
                    assert mock_report.called

    def test_update_schema(self):
        """Test --update-schema functionality."""
        runner = CliRunner()

        with patch("class_generator.cli.update_kind_schema") as mock_update:
            mock_update.return_value = True

            result = runner.invoke(cli=main, args=["--update-schema"])

            assert result.exit_code == 0
            assert mock_update.called

    def test_kind_generation(self):
        """Test generating a specific kind."""
        runner = CliRunner()

        with patch("class_generator.cli.class_generator") as mock_generator:
            mock_generator.return_value = None

            result = runner.invoke(cli=main, args=["-k", "Pod"])

            assert result.exit_code == 0
            mock_generator.assert_called_once()
            # Check that the kind parameter is passed
            call_args = mock_generator.call_args[1]
            assert call_args["kind"] == "Pod"

    def test_kind_generation_with_output_file(self):
        """Test generating a specific kind with output file."""
        runner = CliRunner()

        with patch("class_generator.cli.class_generator") as mock_generator:
            mock_generator.return_value = None

            result = runner.invoke(cli=main, args=["-k", "Pod", "-o", "pod.py"])

            assert result.exit_code == 0
            mock_generator.assert_called_once()
            call_args = mock_generator.call_args[1]
            assert call_args["kind"] == "Pod"
            assert call_args["output_file"] == "pod.py"

    def test_dry_run(self):
        """Test --dry-run flag."""
        runner = CliRunner()

        with patch("class_generator.cli.class_generator") as mock_generator:
            mock_generator.return_value = None

            result = runner.invoke(cli=main, args=["-k", "Pod", "--dry-run"])

            assert result.exit_code == 0
            mock_generator.assert_called_once()
            call_args = mock_generator.call_args[1]
            assert call_args["dry_run"] is True

    def test_add_tests(self):
        """Test --add-tests functionality with -k option."""
        runner = CliRunner()

        # --add-tests requires -k option
        with (
            patch("class_generator.cli.generate_class_generator_tests") as mock_test_gen,
            patch("os.system") as mock_os_system,
        ):
            mock_test_gen.return_value = None
            mock_os_system.return_value = 0  # Simulate successful test run

            result = runner.invoke(cli=main, args=["-k", "Pod", "--add-tests"])

            assert result.exit_code == 0
            mock_test_gen.assert_called_once()
            mock_os_system.assert_called_once_with(
                "uv run --group tests pytest class_generator/tests/test_class_generator.py"
            )

    def test_add_tests_requires_kind(self):
        """Test that --add-tests cannot be used alone."""
        runner = CliRunner()

        result = runner.invoke(cli=main, args=["--add-tests"], catch_exceptions=False)

        # Should fail because it doesn't satisfy our validation
        assert result.exit_code != 0
        # Error is printed to stderr, not stdout

    def test_overwrite_flag(self):
        """Test --overwrite flag functionality."""
        runner = CliRunner()

        with patch("class_generator.cli.class_generator") as mock_generator:
            mock_generator.return_value = None

            result = runner.invoke(cli=main, args=["-k", "Pod", "--overwrite"])

            assert result.exit_code == 0
            mock_generator.assert_called_once()
            call_args = mock_generator.call_args[1]
            assert call_args["overwrite"] is True

    def test_generate_missing(self):
        """Test --generate-missing functionality."""
        runner = CliRunner()

        with patch("class_generator.cli.analyze_coverage") as mock_analyze:
            with patch("class_generator.cli.class_generator") as mock_generator:
                mock_analyze.return_value = {
                    "missing_resources": [{"kind": "ConfigMap"}],
                    "generated_resources": [],
                    "manual_resources": [],
                    "coverage_stats": {
                        "coverage_percentage": 66.7,
                        "total_in_mapping": 3,
                        "total_generated": 2,
                        "total_manual": 0,
                        "missing_count": 1,
                    },
                }
                mock_generator.return_value = None

                result = runner.invoke(cli=main, args=["--generate-missing"], catch_exceptions=False)

                assert result.exit_code == 0
                assert mock_analyze.called
                # Should try to generate ConfigMap
                mock_generator.assert_called_once_with(
                    kind="ConfigMap", output_file="", overwrite=False, add_tests=False, dry_run=False
                )

    def test_mutual_exclusivity_constraints(self):
        """Test mutual exclusivity constraints."""
        runner = CliRunner()

        # Cannot use --add-tests without -k
        result = runner.invoke(cli=main, args=["--add-tests"])
        assert result.exit_code != 0

        # Cannot use --backup without --regenerate-all or --overwrite
        result = runner.invoke(cli=main, args=["--backup", "backup_dir"])
        assert result.exit_code != 0

        # Cannot use --filter without --regenerate-all
        result = runner.invoke(cli=main, args=["--filter", "Pod*"])
        assert result.exit_code != 0

        # When --update-schema is used alone (without --generate-missing),
        # cannot combine with other options like -k, --dry-run, etc.
        result = runner.invoke(cli=main, args=["--update-schema", "-k", "Pod"])
        assert result.exit_code != 0

    def test_required_options(self):
        """Test that at least one main option is required."""
        runner = CliRunner()

        # No options should fail
        result = runner.invoke(cli=main, args=[], catch_exceptions=False)
        assert result.exit_code != 0
        # Error is printed to stderr, not stdout

    def test_update_schema_for_single_resource(self):
        """Test --update-schema-for functionality."""
        runner = CliRunner()

        with patch("class_generator.cli.update_single_resource_schema") as mock_update:
            mock_update.return_value = None

            result = runner.invoke(cli=main, args=["--update-schema-for", "LlamaStackDistribution"])

            assert result.exit_code == 0
            mock_update.assert_called_once_with(kind="LlamaStackDistribution")

    def test_update_schema_for_mutual_exclusivity_with_update_schema(self):
        """Test --update-schema-for and --update-schema are mutually exclusive."""
        runner = CliRunner()

        result = runner.invoke(cli=main, args=["--update-schema", "--update-schema-for", "Pod"])

        # Should fail due to mutual exclusivity
        assert result.exit_code != 0
        assert "mutually exclusive" in result.output

    def test_update_schema_for_cannot_combine_with_kind(self):
        """Test that --update-schema-for cannot be combined with -k/--kind."""
        runner = CliRunner()

        result = runner.invoke(cli=main, args=["--update-schema-for", "Pod", "-k", "Pod"])

        # Should fail due to constraint
        assert result.exit_code != 0

    def test_update_schema_for_resource_not_found(self):
        """Test --update-schema-for with a non-existent resource."""
        runner = CliRunner()

        with patch("class_generator.cli.update_single_resource_schema") as mock_update:
            mock_update.side_effect = ResourceNotFoundError(kind="FakeResource")

            result = runner.invoke(cli=main, args=["--update-schema-for", "FakeResource"], catch_exceptions=False)

            # Should exit with error
            assert result.exit_code != 0


class TestClassGeneratorImportGuard:
    """Test top-level optional/dev dependency import guard in class_generator.cli."""

    @pytest.mark.parametrize("missing_pkg", ["cloup", "jinja2", "pyhelper_utils", "rich"])
    def test_missing_class_generator_package_raises_install_hint(self, missing_pkg: str) -> None:
        """Missing any class-generator dependency raises an actionable hint."""
        real_import = builtins.__import__

        def fake_import(name: str, *args: Any, **kwargs: Any) -> Any:
            if name == missing_pkg or name.startswith(f"{missing_pkg}."):
                raise ModuleNotFoundError(f"No module named '{name}'", name=name)
            return real_import(name, *args, **kwargs)

        with patch.dict(sys.modules), patch("builtins.__import__", side_effect=fake_import):
            for mod_name in list(sys.modules):
                if (
                    mod_name == "class_generator"
                    or mod_name.startswith("class_generator.")
                    or mod_name == missing_pkg
                    or mod_name.startswith(f"{missing_pkg}.")
                ):
                    sys.modules.pop(mod_name, None)

            with pytest.raises(ModuleNotFoundError) as exc_info:
                importlib.import_module("class_generator.cli")

        exc = exc_info.value
        assert "'all' extra" in str(exc)
        assert "openshift-python-wrapper[all]" in str(exc)
        assert "'dev' dependency group" in str(exc)
        assert "uv run class-generator" in str(exc)
        assert f"No module named '{exc.name}'" in str(exc)
        assert (exc.name or "").split(".")[0] == missing_pkg
        assert isinstance(exc.__cause__, ModuleNotFoundError)

    def test_unrelated_module_not_found_propagates_unchanged(self) -> None:
        """Unrelated ModuleNotFoundError is re-raised without rewriting."""
        real_import = builtins.__import__
        original_exc = ModuleNotFoundError("No module named 'some_unrelated_pkg'", name="some_unrelated_pkg")

        def fake_import(name: str, *args: Any, **kwargs: Any) -> Any:
            if name == "cloup":
                raise original_exc
            return real_import(name, *args, **kwargs)

        with patch.dict(sys.modules), patch("builtins.__import__", side_effect=fake_import):
            sys.modules.pop("class_generator.cli", None)
            with pytest.raises(ModuleNotFoundError) as exc_info:
                importlib.import_module("class_generator.cli")

        assert exc_info.value is original_exc
