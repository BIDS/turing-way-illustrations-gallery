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
