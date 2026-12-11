"""Template module: copy its structure, not its contents.

Copy to src/<area>/<module>.py. It shows this project's conventions:
- one module-level logger, never print
- type hints on every parameter and return value, modern syntax
- defaults relative to the repo root; callers pass values from the Hydra config
- LBYL to reject bad input early, EAFP for file reading and parsing
- specific exceptions only; every fallback is logged, other errors re-raised with context
"""

import json
import logging
from os import PathLike
from typing import Any

logger = logging.getLogger(__name__)

type Record = dict[str, Any]


def load_records(
    records_path: str | PathLike = "./data/02-preprocessed/records.json",
) -> list[Record]:
    """Load records from a JSON file; return an empty list if the file is missing."""
    # EAFP: the file usually exists, and checking first could race with another process.
    try:
        with open(records_path, encoding="utf-8") as file:
            records = json.load(file)
    except FileNotFoundError:
        logger.warning(
            "Records file not found at %s. Using an empty list.", records_path
        )
        return []
    except json.JSONDecodeError as error:
        raise ValueError(f"Records file {records_path} is not valid JSON") from error

    logger.info("Loaded %d records from %s", len(records), records_path)
    return records


def batch_records(records: list[Record], batch_size: int = 32) -> list[list[Record]]:
    """Split records into batches of batch_size; the last batch may be smaller."""
    # LBYL: a bad batch size is cheap to check and must fail before any work is done.
    if batch_size < 1:
        raise ValueError(f"batch_size must be at least 1, got {batch_size}")

    batches = [
        records[start : start + batch_size]
        for start in range(0, len(records), batch_size)
    ]
    logger.debug("Made %d batches of up to %d records", len(batches), batch_size)
    return batches
