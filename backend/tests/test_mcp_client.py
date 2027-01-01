"""Tests for the configured MCP client adapter."""

import pytest

from app.tools.mcp import MCPClientAdapter, MCPServerConfig
from app.tools.registry import ToolPermissionError
from app.tools.web import UnsafeURLError


def _adapter(transport=None) -> MCPClientAdapter:
    configs = [
        MCPServerConfig(
            name="trusted",
            url="https://mcp.example.org/rpc",
            allowed_tools=["search_docs"],
        )
    ]
    return MCPClientAdapter(configs, transport=transport)


def test_only_configured_tools_are_listed() -> None:
    assert _adapter().list_tools() == {"trusted": ["search_docs"]}


def test_call_tool_uses_allowlisted_tool() -> None:
    captured: dict[str, object] = {}

    def transport(_config, payload):
        captured.update(payload)
        return {"result": {"content": "ok"}}

    result = _adapter(transport).call_tool("trusted", "search_docs", {"q": "aura"})

    assert result == {"result": {"content": "ok"}}
    assert captured["method"] == "tools/call"
    assert captured["params"] == {"name": "search_docs", "arguments": {"q": "aura"}}


def test_unknown_server_or_tool_denied() -> None:
    adapter = _adapter()
    with pytest.raises(ToolPermissionError):
        adapter.call_tool("trusted", "delete_all", {})
    with pytest.raises(ToolPermissionError):
        adapter.call_tool("unconfigured", "search_docs", {})


def test_default_transport_blocks_ssrf_url() -> None:
    config = MCPServerConfig(name="local", url="http://127.0.0.1:8080/rpc", allowed_tools=["read"])
    with pytest.raises(UnsafeURLError):
        MCPClientAdapter([config]).call_tool("local", "read", {})


def test_from_env_empty_returns_no_servers(monkeypatch) -> None:
    monkeypatch.delenv("AURA_MCP_SERVERS", raising=False)
    assert MCPClientAdapter.from_env().list_tools() == {}
