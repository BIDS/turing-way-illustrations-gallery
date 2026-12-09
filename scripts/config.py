"""Shared config settings. Change values here, not in the scripts."""

# The Zenodo archive. The concept record id always resolves to the latest version.
ZENODO_SITE_URL = "https://zenodo.org"
ZENODO_API_URL = f"{ZENODO_SITE_URL}/api"
ZENODO_CONCEPT_ID = "3332807"
ZENODO_PAGE_SIZE = 25  # The most Zenodo allows without signing in.
USER_AGENT = "zenodo-gallery-script"
REQUEST_TIMEOUT_SECONDS = 120
# Zenodo allows 60 requests a minute to anonymous clients.
SECONDS_BETWEEN_REQUESTS = 1.1
RETRY_ATTEMPTS = 4
RETRY_WAIT_SECONDS = 20
# Answers that mean "this request is wrong", so trying again will not help.
NO_RETRY_STATUS_CODES = (400, 403, 404, 410)

VERSIONS_FILE = "data/zenodo_versions.json"
GALLERY_FILE = "gallery.yml"
THUMBNAILS_DIR = "thumbnails"

# Which files count as illustrations.
IMAGE_EXTENSIONS = ("jpg", "jpeg", "png")

# Thumbnail size in pixels on the longest side, and JPEG quality.
THUMBNAIL_MAX_PX = 640
THUMBNAIL_JPEG_QUALITY = 85

# Runs of words in a file name that mark a version with or without lettering.
# They are removed from titles. Longer runs must come before shorter ones.
WITHOUT_TEXT_MARKERS = (
    ("without", "text", "only"),
    ("without", "text"),
    ("no", "text"),
    ("notext",),
)
WITH_TEXT_MARKERS = (("with", "text"),)
TAG_WITHOUT_TEXT = "Without text"

# Spellings to restore in titles made from file names.
TITLE_WORDS = {
    "ai": "AI",
    "astropy": "Astropy",
    "autspaces": "AutSpaces",
    "doi": "DOI",
    "fair": "FAIR",
    "github": "GitHub",
    "jupyter": "Jupyter",
    "orcid": "ORCID",
    "pandoc": "Pandoc",
    "roche": "Roche",
    "turing": "Turing",
}

GENERATED_HEADER = (
    "# Generated from the Zenodo archive by scripts/gallery.py. Do not edit by hand.\n"
    "# Illustrations by Scriberia with The Turing Way community,"
    " CC-BY 4.0, DOI 10.5281/zenodo.3332807\n"
)
