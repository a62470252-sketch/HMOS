from __future__ import annotations


def block_tool_execution() -> None:
    """Fail before any render, OCR, filesystem mutation, or emitted artifact."""

    raise RuntimeError(
        "generator utility execution is blocked during stabilization; "
        "only no-write configuration validation is allowed"
    )
