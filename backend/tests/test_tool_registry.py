"""Tests for the allowlisted tool registry."""

import time

import pytest

from app.tools.registry import (
    ToolAction,
    ToolPermissionError,
    ToolRegistry,
    ToolSpec,
    ToolValidationError,
)


def _registry() -> ToolRegistry:
    registry = ToolRegistry()
    registry.register(
        ToolSpec("echo", ToolAction.READ, "Echo text", required_args=("text",)),
        lambda text: text.upper(),
    )
    registry.register(
        ToolSpec("slow", ToolAction.READ, "Slow tool", timeout_seconds=0.05),
        lambda: time.sleep(0.3),
    )
    registry.register(
        ToolSpec("write_note", ToolAction.WRITE_REVERSIBLE, "Write note"),
        lambda: "written",
    )
    registry.register(
        ToolSpec("shell", ToolAction.BLOCKED, "Blocked"),
        lambda: "never",
    )
    return registry


def test_read_tool_executes_and_is_audited() -> None:
    registry = _registry()
    result = registry.execute("echo", {"text": "hello"})

    assert result.ok is True
    assert result.output == "HELLO"
    assert len(registry.audit_log) == 1
    assert registry.audit_log[0].tool == "echo"
    assert registry.audit_log[0].ok is True


def test_unknown_and_blocked_tools_denied() -> None:
    registry = _registry()
    with pytest.raises(ToolPermissionError):
        registry.execute("arbitrary_tool", {})
    with pytest.raises(ToolPermissionError):
        registry.execute("shell", {})


def test_write_tool_requires_explicit_approval() -> None:
    registry = _registry()
    with pytest.raises(ToolPermissionError, match="approval"):
        registry.execute("write_note", {})
    assert registry.execute("write_note", {}, allow_write=True).output == "written"


def test_missing_required_arguments_rejected() -> None:
    with pytest.raises(ToolValidationError, match="text"):
        _registry().execute("echo", {})


def test_timeout_is_enforced_and_audited() -> None:
    registry = _registry()
    result = registry.execute("slow", {})

    assert result.ok is False
    assert "timed out" in (result.error or "")
    assert registry.audit_log[-1].ok is False
