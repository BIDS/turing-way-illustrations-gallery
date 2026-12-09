"""Tests for scripts/sync_gallery.py."""

from __future__ import annotations

import pytest

import config
import sync_gallery


def version(record_id: int, created: str, files: list[tuple[str, str]]) -> dict:
    """Build a Zenodo version as the saved version list stores it."""
    return {
        "id": record_id,
        "created": f"{created}T00:00:00+00:00",
        "doi_url": f"https://doi.org/10.5281/zenodo.{record_id}",
        "files": [
            {"key": key, "size": 2**20, "checksum": f"md5:{checksum}"}
            for key, checksum in files
        ],
    }


VERSIONS = [
    version(1, "2019-07-11", [("1728_sprint_45 repo2docker.jpg", "aa")]),
    version(
        2,
        "2020-03-03",
        [("BinderHub.jpg", "aa"), ("ThankYou.jpg", "bb"), ("everything.zip", "zz")],
    ),
    version(
        3,
        "2023-07-20",
        [
            ("data-hazard.jpg", "cc"),
            ("data-hazard-without-text.jpg", "dd"),
            ("data-hazard.pdf", "p1"),
            ("thank-you.jpg", "ee"),
        ],
    ),
]


@pytest.mark.parametrize(
    ("name", "words", "textless"),
    [
        ("FAIRDomains.jpg", ["FAIR", "Domains"], False),
        ("OrcidIDs.jpg", ["Orcid", "IDs"], False),
        ("Modular, open platform.jpg", ["Modular", "open", "platform"], False),
        ("data-hazard-without-text.jpg", ["data", "hazard"], True),
        ("x-without-text-only.jpg", ["x"], True),
        ("Balancing-NoText.jpg", ["Balancing"], True),
        ("Maintainers-notext.jpg", ["Maintainers"], True),
        ("engaging-with-unions-with-text.jpg", ["engaging", "with", "unions"], False),
    ],
)
def test_parse_name(name: str, words: list[str], textless: bool) -> None:
    assert sync_gallery.parse_name(name) == (words, textless)


@pytest.mark.parametrize(
    ("words", "title"),
    [
        (["FAIR", "Domains"], "FAIR domains"),
        (["ai", "for", "research"], "AI for research"),
        (["The", "Turing", "Way", "Chapters"], "The Turing way chapters"),
        (["Orcid", "IDs"], "ORCID IDs"),
    ],
)
def test_make_title(words: list[str], title: str) -> None:
    assert sync_gallery.make_title(words) == title


def test_collect_images_merges_renamed_copies_and_skips_other_files() -> None:
    images = sync_gallery.collect_images(VERSIONS)
    assert len(images) == 5
    assert images[0] == {"release": "July 2019", "record": 2, "name": "BinderHub.jpg"}


def test_build_entries_one_card_per_distinct_image() -> None:
    entries = sync_gallery.build_entries(VERSIONS)
    by_thumbnail = {e["thumbnail"].rsplit("/", 1)[1]: e for e in entries}
    assert set(by_thumbnail) == {
        "binder-hub.jpg",
        "thank-you.jpg",
        "thank-you-2.jpg",
        "data-hazard.jpg",
        "data-hazard-without-text.jpg",
    }
    renamed = by_thumbnail["binder-hub.jpg"]
    assert renamed["tags"] == ["July 2019"]
    assert renamed["url"] == "https://zenodo.org/records/2/files/BinderHub.jpg"
    textless = by_thumbnail["data-hazard-without-text.jpg"]
    assert textless["title"] == "Data hazard"
    assert textless["tags"] == ["July 2023", config.TAG_WITHOUT_TEXT]
    assert by_thumbnail["thank-you-2.jpg"]["tags"] == ["July 2023"]
    # Relative to the page, so the site also works under a sub-path.
    assert renamed["thumbnail"] == f"{config.THUMBNAILS_DIR}/binder-hub.jpg"
    assert [e["title"] for e in entries] == sorted(e["title"] for e in entries)
