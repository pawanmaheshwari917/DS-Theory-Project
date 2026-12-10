"""Save and load the house and settings as JSON files in data/."""

import json
import os

from core.house import House
from core.settings import Settings

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
SAMPLE_PATH = os.path.join(DATA_DIR, "sample_house.json")
STATE_PATH = os.path.join(DATA_DIR, "my_house.json")
HISTORY_PATH = os.path.join(DATA_DIR, "history.json")


def save_state(house, settings, path=STATE_PATH):
    """Write {"house": ..., "settings": ...} to a JSON file."""
    payload = {"house": house.to_dict(), "settings": settings.to_dict()}
    folder = os.path.dirname(path)
    if folder and not os.path.isdir(folder):
        os.makedirs(folder)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)


def load_state(path=STATE_PATH):
    """Return (house, settings). Raises FileNotFoundError / ValueError on problems."""
    with open(path, "r", encoding="utf-8") as f:
        payload = json.load(f)
    if "house" not in payload or "settings" not in payload:
        raise ValueError("The file %s is not a PowerPlan save file." % path)
    return House.from_dict(payload["house"]), Settings.from_dict(payload["settings"])


def load_sample():
    return load_state(SAMPLE_PATH)


def load_or_sample(path=STATE_PATH):
    """Load the user's saved house; fall back to the demo house if missing or broken."""
    try:
        return load_state(path)
    except (OSError, ValueError, KeyError):
        return load_sample()


def save_json(data, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def load_json(path, default=None):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default
