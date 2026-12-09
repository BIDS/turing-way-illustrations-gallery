"""Tests for scripts/gallery.py."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest

import gallery


@pytest.fixture
def ran(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Replace the real steps with ones that only record that they ran."""
    calls: list[str] = []

    def recorder(name: str) -> Callable[[Path], None]:
        return lambda _root: calls.append(name)

    monkeypatch.setattr(
        gallery, "STEPS", {name: recorder(name) for name in gallery.STEPS}
    )
    return calls


def test_all_runs_every_step_in_order(ran: list[str]) -> None:
    gallery.main(["all"])
    assert ran == ["fetch", "sync", "thumbnails"]
