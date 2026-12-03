"""Read-only, offline CSV check: suppressions must not intersect a send list."""
import argparse
import csv
import json
import re
from pathlib import Path

HEADERS = {"email", "email address"}
EMAIL = re.compile(r"[^\s@]+@[^\s@]+\.[^\s@]+")

def load(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        indexes = [i for i, key in enumerate(next(reader, []))
                   if key.strip().casefold() in HEADERS]
        if len(indexes) != 1:
            raise ValueError(f"{path.name}: expected exactly one Email or Email Address column")
        index = indexes[0]
        addresses = set()
        duplicates = 0
        for line, row in enumerate(reader, 2):
            if not row or not any(cell.strip() for cell in row):
                continue
            address = row[index].strip().lower() if index < len(row) else ""
            if not EMAIL.fullmatch(address):
                raise ValueError(f"{path.name}: missing or malformed email on CSV record {line}")
            duplicates += int(address in addresses)
            addresses.add(address)
        return addresses, duplicates

def check(candidate_path, prior_path, delta_path):
    candidates, duplicates = load(candidate_path)
    prior, _ = load(prior_path)
    delta, _ = load(delta_path)
    prior_overlap = candidates & prior
    new_overlap = candidates & (delta - prior)
    return {
        "candidate_unique": len(candidates),
        "candidate_duplicates": duplicates,
        "previously_suppressed_in_candidates": len(prior_overlap),
        "newly_suppressed_in_candidates": len(new_overlap),
        "remaining_after_known_suppressions": len(candidates - prior - delta),
        "check_passed": not prior_overlap and not new_overlap and not duplicates,
    }

def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--candidates", required=True, type=Path)
    cli.add_argument("--prior", required=True, type=Path)
    cli.add_argument("--new", required=True, type=Path, dest="delta")
    args = cli.parse_args(argv)
    try:
        report = check(args.candidates, args.prior, args.delta)
    except (OSError, UnicodeError, csv.Error, ValueError) as err:
        cli.exit(2, f"Input error: {err}\n")
    print(json.dumps(report, indent=2))
    return 0 if report["check_passed"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
