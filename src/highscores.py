import json
import logging

from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

MAX_ENTRIES = 10
MAX_NAME_LENGTH = 10


def is_valid_name(name: Any) -> bool:
    """1 to 10 characters, letters/digits/spaces only, not just spaces."""
    return (
        isinstance(name, str)
        and 0 < len(name) <= MAX_NAME_LENGTH
        and bool(name.strip())
        and all(
            (char.isascii() and char.isalnum()) or char == " "
            for char in name
        )
    )


def is_valid_score(score: Any) -> bool:
    """A non-negative integer (booleans don't count)."""
    return (
        isinstance(score, int)
        and not isinstance(score, bool)
        and score >= 0
    )


def load_highscores(filename: str) -> list[tuple[str, int]]:
    """Read the top 10 scores, best first.

    Never raises: a missing file, unreadable file, invalid JSON or invalid
    entries just give fewer (or no) scores.

    Expected file content:
        [{"name": "Sannaka", "score": 1110}, ...]
    """
    path = Path(filename)

    try:
        data = json.loads(path.read_text(encoding="utf-8"))

    except FileNotFoundError:
        logger.info("No highscore file yet: starting with no scores.")
        return []

    except (OSError, ValueError):
        logger.warning("Could not read '%s': ignoring highscores.", path)
        return []

    if not isinstance(data, list):
        logger.warning("Highscores must be a JSON list: ignoring them.")
        return []

    scores: list[tuple[str, int]] = []

    for entry in data:
        if (
            isinstance(entry, dict)
            and is_valid_name(entry.get("name"))
            and is_valid_score(entry.get("score"))
        ):
            scores.append((entry["name"], entry["score"]))
        else:
            logger.warning("Skipping invalid highscore entry: %r", entry)

    scores.sort(key=lambda item: item[1], reverse=True)

    return scores[:MAX_ENTRIES]
