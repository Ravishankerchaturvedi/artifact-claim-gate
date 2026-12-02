import argparse
import sys

from .core import ConfigError, load_config, scan_file


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="artifact-claim-gate",
        description="Reject text artifacts containing configured banned names.",
    )
    parser.add_argument("paths", nargs="+", help="UTF-8 text artifacts to inspect")
    parser.add_argument("--config", required=True, help="JSON config with banned_names")
    args = parser.parse_args(argv)
    try:
        names, case_sensitive, match_mode = load_config(args.config)
        found_match = False
        for path in args.paths:
            matches = scan_file(path, names, case_sensitive, match_mode)
            found_match = found_match or bool(matches)
            for line_number, name in matches:
                print(f"{path}:{line_number}: banned name matched: {name}")
    except (ConfigError, OSError, UnicodeError) as exc:
        print(f"bad input: {exc}", file=sys.stderr)
        return 2
    return 1 if found_match else 0


if __name__ == "__main__":
    raise SystemExit(main())
