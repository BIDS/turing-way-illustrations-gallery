"""Make the gallery thumbnails from Zenodo.

For each illustration, Zenodo is asked for a small copy of the image. If it
cannot supply one, the original is downloaded and shrunk here. Thumbnails that
already exist are skipped, and ones no longer in gallery.yml are removed.
"""

from __future__ import annotations

import io
import logging
import urllib.error
from pathlib import Path
from typing import Any

import yaml
from PIL import Image

import config
import zenodo_source

logger = logging.getLogger(__name__)

# The originals are far larger than Pillow's default safety limit.
Image.MAX_IMAGE_PIXELS = None


def to_thumbnail(image_bytes: bytes) -> bytes:
    """Return a JPEG that fits the thumbnail size, never enlarging."""
    with Image.open(io.BytesIO(image_bytes)) as image:
        rgb = image.convert("RGB")
        rgb.thumbnail((config.THUMBNAIL_MAX_PX, config.THUMBNAIL_MAX_PX))
        out = io.BytesIO()
        rgb.save(out, "JPEG", quality=config.THUMBNAIL_JPEG_QUALITY, optimize=True)
        return out.getvalue()


def fetch_thumbnail(record_id: int, name: str) -> bytes:
    """Get a thumbnail for one Zenodo file."""
    small = zenodo_source.resized_url(record_id, name, config.THUMBNAIL_MAX_PX)
    try:
        thumbnail = to_thumbnail(zenodo_source.fetch(small))
        logger.debug("Zenodo resized %s", name)
        return thumbnail
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        logger.warning("No resized copy of %s (%s); using the original", name, error)
    return to_thumbnail(zenodo_source.fetch(zenodo_source.file_url(record_id, name)))


def thumbnail_jobs(entries: list[dict[str, Any]]) -> dict[str, tuple[int, str]]:
    """Map each thumbnail file name to the Zenodo file it is made from."""
    return {
        entry["thumbnail"].rsplit("/", 1)[1]: (entry["record"], entry["name"])
        for entry in entries
    }


def write_thumbnails(jobs: dict[str, tuple[int, str]], out_dir: Path) -> int:
    """Create missing thumbnails and delete ones that are no longer wanted."""
    out_dir.mkdir(exist_ok=True)
    for stale in {path.name for path in out_dir.glob("*.jpg")} - set(jobs):
        logger.info("Removing %s", stale)
        (out_dir / stale).unlink()
    missing = sorted(name for name in jobs if not (out_dir / name).exists())
    logger.debug("%d thumbnails already present", len(jobs) - len(missing))
    if missing:
        logger.info("Fetching %d thumbnails from Zenodo", len(missing))
    for count, thumbnail in enumerate(missing, start=1):
        (out_dir / thumbnail).write_bytes(fetch_thumbnail(*jobs[thumbnail]))
        logger.info("Made %s (%d of %d)", thumbnail, count, len(missing))
    return len(missing)


def make_all(root: Path) -> None:
    """Make the thumbnails for every illustration in gallery.yml."""
    gallery = (root / config.GALLERY_FILE).read_text(encoding="utf-8")
    jobs = thumbnail_jobs(yaml.safe_load(gallery))
    logger.info("Checking %d thumbnails in %s/", len(jobs), config.THUMBNAILS_DIR)
    created = write_thumbnails(jobs, root / config.THUMBNAILS_DIR)
    logger.info("Made %d thumbnails; %d already present", created, len(jobs) - created)
