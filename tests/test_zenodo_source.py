"""Tests for scripts/zenodo_source.py."""

from __future__ import annotations

import zenodo_source


def test_zenodo_urls_quote_file_names() -> None:
    assert zenodo_source.view_url(3, "a b.jpg") == (
        "https://zenodo.org/records/3/files/a%20b.jpg"
    )
    assert zenodo_source.file_url(3, "a b.jpg").endswith("/files/a%20b.jpg/content")
    resized = zenodo_source.resized_url(3, "a b.jpg", 640)
    assert "record%3A3%3Aa%20b.jpg/full/!640,640/0/default.jpg" in resized


def test_slim_version_keeps_only_what_is_needed() -> None:
    record = {
        "id": 3,
        "created": "2023-07-20T10:00:00+00:00",
        "doi_url": "https://doi.org/10.5281/zenodo.3",
        "owners": [{"id": 1}],
        "files": [{"key": "a.jpg", "size": 5, "checksum": "md5:aa", "links": {}}],
    }
    assert zenodo_source.slim_version(record) == {
        "id": 3,
        "created": "2023-07-20T10:00:00+00:00",
        "doi_url": "https://doi.org/10.5281/zenodo.3",
        "files": [{"key": "a.jpg", "size": 5, "checksum": "md5:aa"}],
    }
