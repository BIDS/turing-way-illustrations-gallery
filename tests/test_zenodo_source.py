"""Tests for scripts/zenodo_source.py."""

from __future__ import annotations

import json
import urllib.error

import pytest

import config
import zenodo_source


class FakeResponse:
    """Stands in for the object urlopen returns."""

    def __enter__(self) -> FakeResponse:
        return self

    def __exit__(self, *_: object) -> None:
        return None

    def read(self) -> bytes:
        return b"body"


def answer_with(
    monkeypatch: pytest.MonkeyPatch, outcomes: list[FakeResponse | Exception]
) -> None:
    """Make each request get the next outcome: a response, or an error to raise."""

    def fake_urlopen(*_: object, **__: object) -> FakeResponse:
        outcome = outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome

    monkeypatch.setattr(zenodo_source.time, "sleep", lambda _: None)
    monkeypatch.setattr(zenodo_source.urllib.request, "urlopen", fake_urlopen)


def test_fetch_retries_after_a_failed_attempt(monkeypatch: pytest.MonkeyPatch) -> None:
    outcomes = [urllib.error.URLError("busy"), FakeResponse()]
    answer_with(monkeypatch, outcomes)
    assert zenodo_source.fetch("https://example.org/x") == b"body"
    assert outcomes == []


def test_fetch_does_not_retry_a_refused_request(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    url = "https://example.org/x"
    refused = urllib.error.HTTPError(
        url, config.NO_RETRY_STATUS_CODES[0], "refused", None, None
    )
    outcomes = [refused, FakeResponse()]
    answer_with(monkeypatch, outcomes)
    with pytest.raises(urllib.error.HTTPError):
        zenodo_source.fetch(url)
    assert len(outcomes) == 1


def test_fetch_versions_follows_pages(monkeypatch: pytest.MonkeyPatch) -> None:
    def record(record_id: int) -> dict:
        return {"id": record_id, "created": "c", "doi_url": "d", "files": []}

    answers = {
        "records/3332807": {"links": {"versions": "https://z/versions"}},
        "https://z/versions?size=25": {
            "hits": {"hits": [record(2)]},
            "links": {"next": "https://z/page2"},
        },
        "https://z/page2": {"hits": {"hits": [record(1)]}, "links": {}},
    }

    def fake_fetch(url: str) -> bytes:
        key = next(k for k in answers if url.endswith(k))
        return json.dumps(answers[key]).encode()

    monkeypatch.setattr(zenodo_source, "fetch", fake_fetch)
    versions = zenodo_source.fetch_versions()
    assert [v["id"] for v in versions] == [1, 2]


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
