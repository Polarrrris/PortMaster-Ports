#!/usr/bin/env python3
"""prerelease.py ZIP REPO=COMMIT...: makes a pre-release of ZIP in $GH_REPO, unless the newest release has the same files.

The version is the one after the highest there is (v1.3 -> v1.4). The notes list the sources' commits since the newest
release, found by the links to them in its notes. With --dry-run it only prints what it would do.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

OWNER = "Polarrrris"


def gh(*arguments):
    return subprocess.run(["gh", *arguments], check=True, stdout=subprocess.PIPE, text=True).stdout


def contents(path):
    """The files of a zip and what's in them, without the dates."""
    with zipfile.ZipFile(path) as zf:
        return {f: hashlib.sha256(zf.read(f)).hexdigest() for f in zf.namelist() if not f.endswith("/")}


def version(tag):
    found = re.fullmatch(r"v(\d+)\.(\d+)", tag)
    return (int(found[1]), int(found[2])) if found else None


def commits(repo, old, new):
    """The subjects of the commits between two, the newest first, or None if GitHub can't compare them."""
    try:
        found = json.loads(gh("api", f"repos/{OWNER}/{repo}/compare/{old}...{new}"))
    except subprocess.CalledProcessError:
        return None
    if found["status"] not in ("ahead", "identical"):
        return None
    return [c["commit"]["message"].splitlines()[0] for c in reversed(found["commits"]) if len(c["parents"]) < 2]


def main():
    arguments = [a for a in sys.argv[1:] if a != "--dry-run"]
    path, heads = Path(arguments[0]), dict(a.split("=") for a in arguments[1:])
    repo = os.environ["GH_REPO"]
    releases = [r for r in json.loads(gh("api", f"repos/{repo}/releases?per_page=100")) if version(r["tag_name"])]
    releases.sort(key=lambda r: version(r["tag_name"]), reverse=True)
    major, minor, notes = 1, -1, ""
    if releases:
        newest = releases[0]
        (major, minor), notes = version(newest["tag_name"]), newest["body"] or ""
        if any(a["name"] == path.name for a in newest["assets"]):
            with tempfile.TemporaryDirectory() as folder:
                gh("release", "download", newest["tag_name"], "-R", repo, "-p", path.name, "-D", folder)
                old, new = contents(Path(folder) / path.name), contents(path)
            changed = sorted(f for f in old.keys() | new.keys() if old.get(f) != new.get(f))
            if not changed:
                print(f"the same files as {newest['tag_name']}: no release")
                return
            print("changed:", *changed, sep="\n  ")
    tag = f"v{major}.{minor + 1}"

    lines = ["Built automatically from the newest source. While this is marked as a pre-release, nobody has played it on "
             "a handheld yet, and PortMaster doesn't offer it."]
    for name, commit in heads.items():
        old = re.search(rf"github\.com/{OWNER}/{re.escape(name)}/tree/([0-9a-f]{{40}})", notes)
        if old and old[1] != commit:
            found = commits(name, old[1], commit)
            if found:
                lines += ["", f"New in {name}:", ""] + [f"- {subject}" for subject in found]
    links = [f"[{n} {c[:7]}](https://github.com/{OWNER}/{n}/tree/{c})" for n, c in heads.items()]
    lines += ["", f"To install it by hand, unzip `{path.name}` into `roms/ports/`. Keep a backup of your saves.",
              "", "Source: " + " and ".join(links) + "."]
    text = "\n".join(lines) + "\n"
    print(f"{tag}\n{text}")
    if "--dry-run" not in sys.argv:
        gh("release", "create", tag, str(path), "-R", repo, "--prerelease", "--title", f"{repo.split('/')[1]} {tag}",
           "--notes", text)


main()
