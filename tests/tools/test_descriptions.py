"""Tests for triggerdev.tools._descriptions."""

from __future__ import annotations

from triggerdev.tools._descriptions import TOOL_DESCRIPTIONS


class TestDescriptions:
    def test_all_10_tools_have_descriptions(self) -> None:
        expected = {
            "trigger_task",
            "batch_trigger_task",
            "list_runs",
            "get_run",
            "get_run_result",
            "cancel_run",
            "replay_run",
            "list_schedules",
            "create_schedule",
            "delete_schedule",
        }
        assert set(TOOL_DESCRIPTIONS.keys()) == expected

    def test_descriptions_are_nonempty_strings(self) -> None:
        for name, desc in TOOL_DESCRIPTIONS.items():
            assert isinstance(desc, str), f"{name} description is not a string"
            assert len(desc) > 20, f"{name} description too short"

    def test_descriptions_do_not_leak_endpoints(self) -> None:
        for name, desc in TOOL_DESCRIPTIONS.items():
            assert "/api/v1/" not in desc, f"{name} leaks API endpoint"
            assert "Bearer" not in desc, f"{name} leaks auth detail"

    def test_descriptions_do_not_contain_dashes(self) -> None:
        em_dash = "\N{EM DASH}"
        en_dash = "\N{EN DASH}"
        for name, desc in TOOL_DESCRIPTIONS.items():
            assert em_dash not in desc, f"{name} contains em dash"
            assert en_dash not in desc, f"{name} contains en dash"
