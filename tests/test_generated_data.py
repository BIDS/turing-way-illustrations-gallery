"""Checks that the committed, generated files agree with each other.

These fail when the saved Zenodo version list changes
"""

from __future__ import annotations

from pathlib import Path

import yaml

import config
import sync_gallery
import zenodo_source

ROOT = Path(__file__).resolve().parent.parent


def load_gallery() -> list[dict]:
    """Read the committed gallery.yml."""
    return yaml.safe_load((ROOT / config.GALLERY_FILE).read_text("utf-8"))


def test_gallery_matches_the_saved_version_list() -> None:
    expected = sync_gallery.build_entries(zenodo_source.load_versions(ROOT))
    assert load_gallery() == expected


def test_every_card_has_its_own_thumbnail_and_none_are_left_over() -> None:
    gallery = load_gallery()
    wanted = {entry["thumbnail"].rsplit("/", 1)[1] for entry in gallery}
    assert len(wanted) == len(gallery)
    present = {p.name for p in (ROOT / config.THUMBNAILS_DIR).glob("*.jpg")}
    assert present == wanted
