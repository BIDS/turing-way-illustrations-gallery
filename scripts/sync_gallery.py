"""Build gallery.yml from the saved Zenodo version list.

Every image file in every version becomes one card. Files with the same
checksum are the same image, however often it was renamed or re-uploaded, so
each image appears once. It is tagged with the release (Zenodo version) it
first appeared in and titled from the most recent name it was given.
"""

from __future__ import annotations

import datetime
import logging
import re
from pathlib import Path
from typing import Any

import yaml

import config
import zenodo_source

logger = logging.getLogger(__name__)

_CAMEL_BOUNDARY = re.compile(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z]{2})")
_SEPARATORS = re.compile(r"[-_\s,]+")


def _remove_markers(words: list[str], markers: tuple[tuple[str, ...], ...]) -> bool:
    """Delete every marker run from a word list. Return True if any was found."""
    found = False
    for marker in markers:
        start = 0
        while start + len(marker) <= len(words):
            run = tuple(word.lower() for word in words[start : start + len(marker)])
            if run == marker:
                del words[start : start + len(marker)]
                found = True
            else:
                start += 1
    return found


def parse_name(name: str) -> tuple[list[str], bool]:
    """
    Split a file name such as ``FAIRDomains.jpg`` into its words.
    Remove words with any with-text or without-text marker
    """
    spaced = _CAMEL_BOUNDARY.sub(" ", name.rsplit(".", 1)[0])
    words = [word for word in _SEPARATORS.split(spaced) if word]
    textless = _remove_markers(words, config.WITHOUT_TEXT_MARKERS)
    _remove_markers(words, config.WITH_TEXT_MARKERS)
    return words, textless


def make_title(words: list[str]) -> str:
    """
    Make a sentence-case title from a file name's words.

    Words with two or more capitals are kept as they are, and the spellings
    in config.TITLE_WORDS are restored: ``FAIR``, ``Domains`` -> ``FAIR domains``.
    """
    fixed = [
        config.TITLE_WORDS.get(word.lower())
        or (word if sum(c.isupper() for c in word) > 1 else word.lower())
        for word in words
    ]
    title = " ".join(fixed)
    return title[:1].upper() + title[1:]


def release_label(version: dict[str, Any]) -> str:
    """Name a release by the month it was uploaded: ``July 2019``."""
    created = datetime.date.fromisoformat(version["created"][:10])
    return created.strftime("%B %Y")


def collect_images(versions: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    Find the distinct images across all versions.
    Return One dict per checksum, in order of first appearance, holding the
    release it first appeared in (``release``) and where it lives now
    (``record`` and ``name``, from the most recent version holding it).
    """
    images: dict[str, dict[str, Any]] = {}
    file_count = 0
    for version in sorted(versions, key=lambda v: v["id"]):
        for file in version["files"]:
            extension = file["key"].rsplit(".", 1)[-1].lower()
            if extension not in config.IMAGE_EXTENSIONS:
                continue
            file_count += 1
            image = images.setdefault(
                file["checksum"], {"release": release_label(version)}
            )
            if image.get("name") not in (None, file["key"]):
                logger.debug(
                    "Same image, new name in version %d: %s was %s",
                    version["id"],
                    file["key"],
                    image["name"],
                )
            image["record"], image["name"] = version["id"], file["key"]
    logger.info(
        "Found %d distinct images in %d image files across %d versions",
        len(images),
        file_count,
        len(versions),
    )
    return list(images.values())


def build_entries(versions: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    From zenodo version, build one gallery entry per distinct image, sorted by title.
    Returns the entries. Each card links to the full-size image on Zenodo.
    """
    entries, used = [], set()
    for image in collect_images(versions):
        words, textless = parse_name(image["name"])
        base = "-".join(words + (["without", "text"] if textless else []))
        slug = re.sub(r"[^a-z0-9]+", "-", base.lower()).strip("-") or "untitled"
        unique, counter = slug, 2
        while unique in used:
            unique, counter = f"{slug}-{counter}", counter + 1
        if unique != slug:
            logger.debug("Name %s already taken; using %s", slug, unique)
        used.add(unique)
        tags = [image["release"]] + ([config.TAG_WITHOUT_TEXT] if textless else [])
        entries.append(
            {
                "title": make_title(words),
                "thumbnail": f"/{config.THUMBNAILS_DIR}/{unique}.jpg",
                "url": zenodo_source.view_url(image["record"], image["name"]),
                "tags": tags,
                "record": image["record"],
                "name": image["name"],
            }
        )
    return sorted(entries, key=lambda e: (e["title"].lower(), e["thumbnail"]))


def write_gallery(root: Path) -> None:
    """Write gallery.yml from the saved version list."""
    logger.info("Building gallery entries from %s", config.VERSIONS_FILE)
    entries = build_entries(zenodo_source.load_versions(root))
    text = yaml.safe_dump(entries, allow_unicode=True, sort_keys=False, width=1000)
    (root / config.GALLERY_FILE).write_text(
        config.GENERATED_HEADER + text, encoding="utf-8"
    )
    logger.info("Wrote %d illustrations to %s", len(entries), config.GALLERY_FILE)
