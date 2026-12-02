import json
import re
from pathlib import Path


class ConfigError(ValueError):
    """The configuration is missing or has the wrong shape."""


def load_config(path):
    try:
        with open(path, encoding="utf-8") as handle:
            config = json.load(handle)
    except (OSError, json.JSONDecodeError) as exc:
        raise ConfigError(f"could not read config: {exc}") from exc
    if not isinstance(config, dict) or not isinstance(config.get("banned_names"), list):
        raise ConfigError("config must be an object with a banned_names list")
    names = []
    for value in config["banned_names"]:
        if not isinstance(value, str) or not value.strip():
            raise ConfigError("every banned name must be a non-empty string")
        names.append(value)
    if len(set(names)) != len(names):
        raise ConfigError("banned_names must not contain duplicates")
    case_sensitive = config.get("case_sensitive", False)
    if not isinstance(case_sensitive, bool):
        raise ConfigError("case_sensitive must be a boolean")
    match_mode = config.get("match_mode", "substring")
    if match_mode not in {"substring", "whole_word"}:
        raise ConfigError("match_mode must be 'substring' or 'whole_word'")
    return names, case_sensitive, match_mode


def scan_file(path, names, case_sensitive=False, match_mode="substring"):
    """Return matches as (line number, configured name)."""
    text = Path(path).read_text(encoding="utf-8")
    haystack_names = names if case_sensitive else [name.casefold() for name in names]
    matches = []
    for line_number, line in enumerate(text.splitlines(), 1):
        haystack = line if case_sensitive else line.casefold()
        for original, needle in zip(names, haystack_names):
            if match_mode == "whole_word":
                found = re.search(r"(?<!\w)" + re.escape(needle) + r"(?!\w)", haystack)
            else:
                found = needle in haystack
            if found:
                matches.append((line_number, original))
    return matches
