"""Allowlisted tool registry with schemas, permissions, timeouts, and audit."""

import hashlib
import json
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeout
from dataclasses import dataclass
from enum import StrEnum
from typing import Any

from app.repositories.runs import utc_now


class ToolAction(StrEnum):
    READ = "read"
    WRITE_REVERSIBLE = "write_reversible"
    WRITE_CONSEQUENTIAL = "write_consequential"
    BLOCKED = "blocked"


class ToolPermissionError(PermissionError):
    """Raised when a tool call is not permitted."""


class ToolValidationError(ValueError):
    """Raised when tool arguments fail schema validation."""


@dataclass(frozen=True)
class ToolSpec:
    name: str
    action: ToolAction
    description: str
    timeout_seconds: float = 10.0
    required_args: tuple[str, ...] = ()


@dataclass(frozen=True)
class ToolResult:
    tool: str
    ok: bool
    output: Any = None
    error: str | None = None


@dataclass(frozen=True)
class ToolAuditRecord:
    tool: str
    action: ToolAction
    arguments_hash: str
    ok: bool
    duration_ms: int
    created_at: str


def hash_arguments(arguments: dict[str, Any]) -> str:
    return hashlib.sha256(
        json.dumps(arguments, sort_keys=True, default=str).encode("utf-8")
    ).hexdigest()


class ToolRegistry:
    """Execute only registered, allowlisted tools under explicit permissions."""

    def __init__(self) -> None:
        self._specs: dict[str, ToolSpec] = {}
        self._handlers: dict[str, Callable[..., Any]] = {}
        self._audit: list[ToolAuditRecord] = []

    def register(self, spec: ToolSpec, handler: Callable[..., Any]) -> None:
        self._specs[spec.name] = spec
        self._handlers[spec.name] = handler

    def get(self, name: str) -> ToolSpec | None:
        return self._specs.get(name)

    def list_specs(self) -> list[ToolSpec]:
        return list(self._specs.values())

    @property
    def audit_log(self) -> list[ToolAuditRecord]:
        return list(self._audit)

    def execute(
        self, name: str, arguments: dict[str, Any], *, allow_write: bool = False
    ) -> ToolResult:
        spec = self._specs.get(name)
        if spec is None or spec.action == ToolAction.BLOCKED:
            raise ToolPermissionError(f"tool not allowed: {name}")
        if spec.action != ToolAction.READ and not allow_write:
            raise ToolPermissionError(f"tool {name} requires explicit approval")

        missing = [key for key in spec.required_args if key not in arguments]
        if missing:
            raise ToolValidationError(f"missing required arguments: {', '.join(missing)}")

        started = time.monotonic()
        handler = self._handlers[name]
        try:
            with ThreadPoolExecutor(max_workers=1) as pool:
                future = pool.submit(handler, **arguments)
                output = future.result(timeout=spec.timeout_seconds)
            result = ToolResult(tool=name, ok=True, output=output)
        except FutureTimeout:
            result = ToolResult(tool=name, ok=False, error="tool timed out")
        except Exception as exc:  # noqa: BLE001 - tool failures are returned, not raised
            result = ToolResult(tool=name, ok=False, error=f"{type(exc).__name__}: {exc}")

        self._audit.append(
            ToolAuditRecord(
                tool=name,
                action=spec.action,
                arguments_hash=hash_arguments(arguments),
                ok=result.ok,
                duration_ms=int((time.monotonic() - started) * 1000),
                created_at=utc_now(),
            )
        )
        return result
