"""Build the gallery data from Zenodo."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

import make_thumbnails
import sync_gallery
import zenodo_source

ROOT = Path(__file__).resolve().parent.parent
STEPS = {
    "fetch": zenodo_source.save_versions,
    "sync": sync_gallery.write_gallery,
    "thumbnails": make_thumbnails.make_all,
}
ALL = "all"
LOG_FORMAT = "%(levelname)-7s %(message)s"
# --verbose turns on debug detail for these scripts only, not for libraries.
OWN_LOGGERS = ("zenodo_source", "sync_gallery", "make_thumbnails")


def main(argv: list[str] | None = None) -> None:
    """Run the chosen step, or every step in order.

    Args:
        argv: Command-line arguments. Defaults to those the script was run with.
    """
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("step", choices=[ALL, *STEPS])
    parser.add_argument(
        "-v", "--verbose", action="store_true", help="show debug detail as well"
    )
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)
    for name in OWN_LOGGERS:
        logging.getLogger(name).setLevel(
            logging.DEBUG if args.verbose else logging.INFO
        )
    for name in STEPS if args.step == ALL else [args.step]:
        STEPS[name](ROOT)


if __name__ == "__main__":
    main()
