"""Talk to Zenodo: list the archive's versions and build file addresses."""

from __future__ import annotations

import json
import logging
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

import config

logger = logging.getLogger(__name__)

# The fields of each Zenodo version that the gallery uses.
_KEPT_FIELDS = ("id", "created", "doi_url")


def fetch(url: str) -> bytes:
    """Download a URL, waiting and retrying when Zenodo is busy."""
    request = urllib.request.Request(url, headers={"User-Agent": config.USER_AGENT})
    for attempt in range(1, config.RETRY_ATTEMPTS + 1):
        time.sleep(config.SECONDS_BETWEEN_REQUESTS)
        started = time.monotonic()
        try:
            with urllib.request.urlopen(
                request, timeout=config.REQUEST_TIMEOUT_SECONDS
            ) as response:
                body = response.read()
            logger.debug("GET %s (%.1f s)", url, time.monotonic() - started)
            return body
        except (urllib.error.URLError, TimeoutError) as error:
            refused = getattr(error, "code", None) in config.NO_RETRY_STATUS_CODES
            if refused or attempt == config.RETRY_ATTEMPTS:
                raise
            logger.warning("Attempt %d failed (%s); retrying", attempt, error)
            time.sleep(config.RETRY_WAIT_SECONDS)
    raise AssertionError("RETRY_ATTEMPTS must be at least 1")


def slim_version(record: dict[str, Any]) -> dict[str, Any]:
    """Keep only the parts of a Zenodo version record the gallery needs."""
    version = {name: record[name] for name in _KEPT_FIELDS}
    version["files"] = [
        {"key": f["key"], "size": f["size"], "checksum": f["checksum"]}
        for f in record["files"]
    ]
    return version


def fetch_versions() -> list[dict[str, Any]]:
    """Fetch every version of the archive from Zenodo, oldest first."""
    logger.info("Asking Zenodo for the archive's versions")
    latest = json.loads(
        fetch(f"{config.ZENODO_API_URL}/records/{config.ZENODO_CONCEPT_ID}")
    )
    url = f"{latest['links']['versions']}?size={config.ZENODO_PAGE_SIZE}"
    versions: list[dict[str, Any]] = []
    page_number = 0
    while url:
        page = json.loads(fetch(url))
        page_number += 1
        hits = page["hits"]["hits"]
        logger.info("Fetched page %d: %d versions", page_number, len(hits))
        versions += [slim_version(record) for record in hits]
        url = page.get("links", {}).get("next")
    return sorted(versions, key=lambda version: version["id"])


def save_versions(root: Path) -> None:
    """Fetch the version list and save it in the project."""
    versions = fetch_versions()
    path = root / config.VERSIONS_FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(versions, indent=1) + "\n", encoding="utf-8")
    logger.info("Saved %d versions to %s", len(versions), config.VERSIONS_FILE)


def load_versions(root: Path) -> list[dict[str, Any]]:
    """Read the saved version list."""
    return json.loads((root / config.VERSIONS_FILE).read_text(encoding="utf-8"))


def view_url(record_id: int, name: str) -> str:
    """Return the address that shows one file, full size, in the browser."""
    quoted = urllib.parse.quote(name)
    return f"{config.ZENODO_SITE_URL}/records/{record_id}/files/{quoted}"


def file_url(record_id: int, name: str) -> str:
    """Return the download address of one file in one version."""
    quoted = urllib.parse.quote(name)
    return f"{config.ZENODO_API_URL}/records/{record_id}/files/{quoted}/content"


def resized_url(record_id: int, name: str, max_px: int) -> str:
    """Return the address of a copy resized by Zenodo to fit a square box."""
    quoted = urllib.parse.quote(f"record:{record_id}:{name}")
    size = f"!{max_px},{max_px}"
    return f"{config.ZENODO_API_URL}/iiif/{quoted}/full/{size}/0/default.jpg"
