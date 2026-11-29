#!/usr/bin/env python3
"""Print Lighthouse's version and its performance and accessibility scores from one JSON report, and fail under 95.

Usage: scripts/lighthouse-scores.py REPORT.json [MINIMUM]

CI runs it after Lighthouse writes the report (.forgejo/workflows/build.yaml). The bound of 95 on both categories is
the site's performance target. Exit 0 when both scores reach the minimum, 1 when either is
under it or missing, 2 on a bad call.
"""

import json
import sys

CATEGORIES = ("performance", "accessibility")


def main(argv):
    if len(argv) not in (2, 3):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    try:
        minimum = int(argv[2]) if len(argv) == 3 else 95
    except ValueError:
        print(f"MINIMUM must be a whole number, not {argv[2]!r}", file=sys.stderr)
        return 2
    with open(argv[1], encoding="utf-8") as fh:
        report = json.load(fh)

    print(f"Lighthouse {report.get('lighthouseVersion', '?')} on {report.get('finalDisplayedUrl', '?')}")
    failed = False
    for name in CATEGORIES:
        score = (report.get("categories", {}).get(name) or {}).get("score")
        if score is None:
            print(f"{name}: no score in the report")
            failed = True
            continue
        points = round(score * 100)
        verdict = "ok" if points >= minimum else f"UNDER {minimum}"
        print(f"{name}: {points} ({verdict})")
        failed = failed or points < minimum
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
