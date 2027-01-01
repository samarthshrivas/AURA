"""Configured MCP client adapter exposing only trusted, allowlisted tools."""

import json
import os
import urllib.request
from collections.abc import Callable
from typing import Any, cast

from pydantic import BaseModel, Field

from app.tools.registry import ToolPermissionError
from app.tools.web import validate_url


class MCPServerConfig(BaseModel):
    name: str = Field(min_length=1)
    url: str
    allowed_tools: list[str] = Field(default_factory=list)
    timeout_seconds: float = Field(default=10.0, gt=0)


class MCPClientAdapter:
    """Call only explicitly configured MCP servers and allowlisted tool names."""

    def __init__(
        self,
        configs: list[MCPServerConfig],
        transport: Callable[[MCPServerConfig, dict[str, Any]], dict[str, Any]] | None = None,
    ) -> None:
        self._configs = {config.name: config for config in configs}
        self._transport = transport or self._default_transport

    @classmethod
    def from_env(cls) -> "MCPClientAdapter":
        raw = os.environ.get("AURA_MCP_SERVERS", "").strip()
        if not raw:
            return cls([])
        return cls([MCPServerConfig.model_validate(item) for item in json.loads(raw)])

    def _default_transport(
        self, config: MCPServerConfig, payload: dict[str, Any]
    ) -> dict[str, Any]:
        validate_url(config.url)
        request = urllib.request.Request(
            config.url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json", "Accept": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=config.timeout_seconds) as response:
            return cast(dict[str, Any], json.loads(response.read().decode("utf-8")))

    def list_tools(self) -> dict[str, list[str]]:
        return {name: list(config.allowed_tools) for name, config in self._configs.items()}

    def call_tool(
        self, server_name: str, tool_name: str, arguments: dict[str, Any]
    ) -> dict[str, Any]:
        config = self._configs.get(server_name)
        if config is None or tool_name not in config.allowed_tools:
            raise ToolPermissionError(f"MCP tool not allowed: {server_name}/{tool_name}")
        return self._transport(
            config,
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {"name": tool_name, "arguments": arguments},
            },
        )
