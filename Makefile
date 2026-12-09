# Shortcuts for the gallery. Run "make" on its own to list them.

# Add VERBOSE=1 to a data command for debug detail: make fetch VERBOSE=1
GALLERY := uv run python scripts/gallery.py $(if $(VERBOSE),--verbose)
SOURCES := scripts tests

.DEFAULT_GOAL := help
.PHONY: help install fetch sync thumbnails data test lint format check start build clean

help: ## List the commands
	@grep -E '^[a-z]+:.*## ' $(MAKEFILE_LIST) | awk -F ':.*## ' '{printf "  make %-11s %s\n", $$1, $$2}'

install: ## Install the Python version and libraries the scripts need
	uv sync

fetch: ## Save Zenodo's current version list (needs internet)
	$(GALLERY) fetch

sync: ## Rebuild gallery.yml from the saved version list
	$(GALLERY) sync

thumbnails: ## Fetch any thumbnails that are missing
	$(GALLERY) thumbnails

data: ## Run fetch, sync and thumbnails in order
	$(GALLERY) all

test: ## Run the tests
	uv run pytest

lint: ## Check the code for problems and formatting
	uv run ruff check $(SOURCES)
	uv run ruff format --check $(SOURCES)

format: ## Fix formatting and import order
	uv run ruff check --fix $(SOURCES)
	uv run ruff format $(SOURCES)

check: lint test ## Run lint and test

start: ## Preview the site, reloading as files change
	myst start

build: ## Build the static site into _build/html
	myst build --html

clean: ## Delete the built site
	rm -rf _build
