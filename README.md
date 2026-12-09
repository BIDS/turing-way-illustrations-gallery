# The Turing Way Scriberia illustrations

A single page showing 249 Scriberia illustrations made with The Turing Way community, built from the [Zenodo archive](https://doi.org/10.5281/zenodo.3332807). It has a box that filters the cards as you type, and each card opens the full-size image on Zenodo.

## Run using Make. Commands at a glance

Run `make` on its own to list every shortcut. The ones you will use most:

| Command | What it does |
| --- | --- |
| `make install` | Installs the Python version and libraries the scripts need (once). |
| `make fetch` | Saves Zenodo's current version list. Needs internet. |
| `make sync` | Rebuilds `gallery.yml` from the saved list. Offline and instant. |
| `make thumbnails` | Fetches any thumbnails that are missing. |
| `make data` | Runs fetch, sync and thumbnails in order. |
| `make start` | Previews the site, reloading as files change. |
| `make build` | Builds the static site into `_build/html`. |
| `make check` | Runs the linters and the tests. |

Each shortcut runs one of the longer commands described below, which still work on their own.

The data commands report what they are doing as they go. For more detail, such as every address requested from Zenodo and which images were recognised as renamed copies, add `VERBOSE=1`:

```bash
make fetch VERBOSE=1
```

## Run it using myst

You need Node.js 22 or newer.

```bash
npm install -g mystmd
myst start
```

Open the address it prints. To make a static site:

```bash
myst build --html
```

The output is in `_build/html`.

## Rebuild from Zenodo

The scripts are managed with [uv](https://docs.astral.sh/uv/), which installs the right Python and libraries for you. Install uv, then:

```bash
uv sync
uv run python scripts/gallery.py all

# you can also run individual scripts. Use --verbose for detailed logs
uv run python scripts/gallery.py fetch
uv run python scripts/gallery.py sync
uv run python scripts/gallery.py thumbnails
```

`uv sync` creates a `.venv` folder with the versions pinned in `uv.lock`. You only need it once, and again after `pyproject.toml` changes.

This asks Zenodo for the archive's current versions, rebuilds `gallery.yml` and fetches any missing thumbnails. Each step can be run on its own: `fetch`, `sync` or `thumbnails` in place of `all`. Zenodo resizes each image on request, which takes several seconds per new thumbnail.

Run the tests and checks with:

```bash
uv run pytest
uv run ruff check scripts tests
uv run ruff format --check scripts tests
```

To add a library, use `uv add <name>` (or `uv add --dev <name>` for a development tool). It updates `pyproject.toml` and `uv.lock` together.

## Publish it

The site is published to GitHub Pages by `.github/workflows/deploy.yml`. On every push to `main` it builds the site and publishes `_build/html`. It can also be run by hand from the repository's Actions tab.

One-time setup: in the repository settings, under Pages, set the source to "GitHub Actions".

The workflow assumes a project site at `<owner>.github.io/<repository>/`. For a custom domain or a user site, set `BASE_URL` in the workflow to an empty string.

## How the gallery is built

- **One card per image.** Every JPEG or PNG uploaded to Zenodo as a file of its own, in any of the archive's 13 versions.
- **Duplicates.** Zenodo gives each file a checksum. Files with the same checksum are the same image, so an image renamed or re-uploaded in a later version appears once.
- **Title.** Made from the most recent file name: `FAIRDomains.jpg` becomes "FAIR domains".
- **Tags.** The month the image was first uploaded to Zenodo, plus "Without text" when the file name says so.
- **Link.** The full-size image on Zenodo, which opens in the browser.
- **Layout.** Three cards per row, spread into the space the theme leaves empty right of the text. Both are set in `index.md` (`:grid-columns:` and the `col-page-right` class).

## Credit and licence

Illustrations created by Scriberia with The Turing Way community, used under a CC-BY 4.0 licence. DOI: 10.5281/zenodo.3332807