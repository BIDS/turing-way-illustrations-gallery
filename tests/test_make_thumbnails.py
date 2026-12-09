"""Tests for scripts/make_thumbnails.py."""

from __future__ import annotations

import io
import urllib.error
from pathlib import Path

import pytest
from PIL import Image

import config
import make_thumbnails
import zenodo_source


def jpeg(size: tuple[int, int]) -> bytes:
    """Return the bytes of a blank JPEG."""
    out = io.BytesIO()
    Image.new("RGB", size).save(out, "JPEG")
    return out.getvalue()


def test_to_thumbnail_shrinks_but_never_enlarges() -> None:
    big = (config.THUMBNAIL_MAX_PX * 4, config.THUMBNAIL_MAX_PX * 2)
    small = (config.THUMBNAIL_MAX_PX // 2, config.THUMBNAIL_MAX_PX // 4)
    shrunk = Image.open(io.BytesIO(make_thumbnails.to_thumbnail(jpeg(big))))
    assert shrunk.size == (config.THUMBNAIL_MAX_PX, config.THUMBNAIL_MAX_PX // 2)
    kept = Image.open(io.BytesIO(make_thumbnails.to_thumbnail(jpeg(small))))
    assert kept.size == small


def test_fetch_thumbnail_falls_back_to_the_original(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    asked: list[str] = []

    def fake_fetch(url: str) -> bytes:
        asked.append(url)
        if "/iiif/" in url:
            raise urllib.error.URLError("no resized copy")
        return jpeg((config.THUMBNAIL_MAX_PX * 2, config.THUMBNAIL_MAX_PX))

    monkeypatch.setattr(zenodo_source, "fetch", fake_fetch)
    result = make_thumbnails.fetch_thumbnail(3, "a.jpg")
    assert len(asked) == 2
    assert Image.open(io.BytesIO(result)).size[0] == config.THUMBNAIL_MAX_PX


def test_thumbnail_jobs_map_file_names_to_zenodo_files() -> None:
    entry = {"thumbnail": "/thumbnails/a-b.jpg", "record": 3, "name": "A B.jpg"}
    assert make_thumbnails.thumbnail_jobs([entry]) == {"a-b.jpg": (3, "A B.jpg")}


def test_write_thumbnails_skips_existing_and_removes_stale(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "kept.jpg").write_bytes(b"x")
    (tmp_path / "stale.jpg").write_bytes(b"x")
    monkeypatch.setattr(make_thumbnails, "fetch_thumbnail", lambda *_: b"new")
    jobs = {"kept.jpg": (3, "k.jpg"), "new.jpg": (3, "n.jpg")}
    assert make_thumbnails.write_thumbnails(jobs, tmp_path) == 1
    assert sorted(p.name for p in tmp_path.iterdir()) == ["kept.jpg", "new.jpg"]
    assert (tmp_path / "kept.jpg").read_bytes() == b"x"
