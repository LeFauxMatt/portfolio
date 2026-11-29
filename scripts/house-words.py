#!/usr/bin/env python3
"""Fail when a tracked file, a file path or a commit message holds a house word.

The list is the entry of a JSON file whose `repos` array holds {path, terms}; this repo's entry is the one whose
path ends in a folder named `portfolio`, any case. The file is in a private repo (env HOUSE_WORDS_REPO as owner/name and
HOUSE_WORDS_PATH), fetched from Forgejo's API with the read-only token in CI_TOKEN. The entry's `terms` follow that
file's rule: a plain term matches case-insensitively anywhere, even inside a word; a term written /like this/ is a
case-insensitive regular expression. A hit prints where it is and the term's number in the list, never the term, so
the job's log does not repeat the list.

Exit 0 when clean, 1 on a hit, 2 when the list cannot be read (a missing list fails the build rather than pass it).
Run locally with HOUSE_WORDS_FILE=<path to the JSON> in place of the four variables.
"""
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request

API = os.environ.get("GITHUB_SERVER_URL", "").rstrip("/") + "/api/v1"  # Forgejo Actions sets the server URL
ENTRY = "portfolio"


def load_terms():
    if os.environ.get("HOUSE_WORDS_FILE"):
        with open(os.environ["HOUSE_WORDS_FILE"], encoding="utf-8") as f:
            data = json.load(f)
    else:
        repo, path, token = (os.environ.get(k, "") for k in ("HOUSE_WORDS_REPO", "HOUSE_WORDS_PATH", "CI_TOKEN"))
        if not (repo and path and token and API.startswith("http")):
            sys.exit("house-words: GITHUB_SERVER_URL, HOUSE_WORDS_REPO, HOUSE_WORDS_PATH and CI_TOKEN must all be set")
        url = f"{API}/repos/{repo}/raw/{urllib.parse.quote(path)}"
        req = urllib.request.Request(url, headers={"Authorization": f"token {token}"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                data = json.load(r)
        except Exception as e:  # any failure to read the list fails the build
            print(f"house-words: cannot read the list: {type(e).__name__}", file=sys.stderr)
            sys.exit(2)
    entries = [e for e in data.get("repos", []) if str(e.get("path", "")).rstrip("/").rsplit("/", 1)[-1].lower() == ENTRY]
    terms = entries[0].get("terms") if len(entries) == 1 else None
    if not terms:
        print(f"house-words: the list needs exactly one entry for a {ENTRY} folder, with terms", file=sys.stderr)
        sys.exit(2)
    out = []
    for t in terms:
        if len(t) > 2 and t.startswith("/") and t.endswith("/"):
            out.append(re.compile(t[1:-1], re.I))
        else:
            out.append(re.compile(re.escape(t), re.I))
    return out


def git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def main():
    terms = load_terms()
    hits = 0

    def check(where, text):
        nonlocal hits
        for n, pat in enumerate(terms, 1):
            if pat.search(text):
                print(f"{where}: house word #{n}")
                hits += 1

    for path in git("ls-files", "-z").split("\0"):
        if not path:
            continue
        check(f"path {path}", path)
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                for i, line in enumerate(f, 1):
                    check(f"{path}:{i}", line)
        except (IsADirectoryError, FileNotFoundError):
            continue
    for entry in git("log", "--format=%H%x00%B%x01").split("\x01"):
        sha, _, msg = entry.strip().partition("\0")
        if sha:
            check(f"commit {sha[:10]}", msg)
    if hits:
        print(f"house-words: {hits} hit(s); remove them before this can deploy", file=sys.stderr)
        return 1
    print(f"house-words: clean against {len(terms)} terms")
    return 0


if __name__ == "__main__":
    sys.exit(main())
