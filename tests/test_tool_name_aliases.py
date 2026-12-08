"""Tests for normalizing client-specific tool names."""

from __future__ import annotations

import pytest

from preflight.config import DEFAULT_EXCLUDE_TOOLS, is_tool_excluded


@pytest.mark.parametrize(
    "name",
    [
        "preflight_retrieve",
        "mcp__preflight__preflight_retrieve",
        "mcp_preflight_preflight_retrieve",
        "preflight_preflight_retrieve",
        "preflight__preflight_retrieve",
    ],
)
def test_retrieve_tool_aliases_are_excluded(name: str) -> None:
    assert is_tool_excluded(name, DEFAULT_EXCLUDE_TOOLS)


def test_unrelated_underscored_tool_names_are_not_excluded() -> None:
    assert not is_tool_excluded("my_preflight_retrieve", DEFAULT_EXCLUDE_TOOLS)
    assert not is_tool_excluded("other_Read", DEFAULT_EXCLUDE_TOOLS)
