#!/usr/bin/env python3
"""Verify every package name exists in official Arch repo metadata.

Downloads core.db, extra.db and multilib.db (small tar.gz indexes) and
matches package names. Proves names exist TODAY; it does NOT prove
dependency resolution, signatures, sizes or install success.
"""
import io
import re
import sys
import tarfile
import urllib.request
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIRROR = "https://geo.mirror.pkgbuild.com"

def repo_names(repo):
    url = f"{MIRROR}/{repo}/os/x86_64/{repo}.db"
    with urllib.request.urlopen(url, timeout=60) as fh:
        data = fh.read()
    names = set()
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tf:
        for member in tf.getmembers():
            if member.name.endswith("/desc"):
                dirname = member.name.split("/")[0]
                # strip -pkgver-pkgrel (last two dash components)
                base = re.sub(r"-[^-]+-[^-]+$", "", dirname)
                names.add(base)
    return names

def main():
    pk = os.path.join(ROOT, "archiso", "packages.x86_64")
    wanted = [l.strip() for l in open(pk) if l.strip() and not l.startswith("#")]
    known = set()
    for repo in ("core", "extra", "multilib"):
        try:
            got = repo_names(repo)
            print(f"{repo}: {len(got)} packages indexed")
            known |= got
        except Exception as e:
            print(f"ERROR fetching {repo}: {e}", file=sys.stderr)
            sys.exit(2)
    missing = [n for n in wanted if n not in known]
    if missing:
        print(f"MISSING ({len(missing)}):")
        for n in missing:
            print(" -", n)
        sys.exit(1)
    print(f"All {len(wanted)} package names found in core/extra/multilib metadata.")

if __name__ == "__main__":
    main()
