#!/usr/bin/env python3
"""Apply the local patches in tools/vendor-patches to the vendored crates.

Run from src/rust (as tools/update-vendor.sh does) with a populated vendor/
directory. Patch paths are relative to vendor/ (applied with `patch -p1`).

cargo verifies the checksum of every vendored file, so the entries of the
patched files in each crate's .cargo-checksum.json are refreshed afterwards.

A patch that no longer applies stops the update: drop it from
tools/vendor-patches once upstream ships the fix.
"""
import glob
import hashlib
import json
import os
import subprocess
import sys

HERE = os.getcwd()
VENDOR = os.path.join(HERE, "vendor")
PATCHES = os.path.normpath(os.path.join(HERE, "..", "..", "tools", "vendor-patches"))


def refresh_checksums():
    for crate in sorted(os.listdir(VENDOR)):
        cj = os.path.join(VENDOR, crate, ".cargo-checksum.json")
        if not os.path.exists(cj):
            continue
        with open(cj, encoding="utf-8") as fh:
            data = json.load(fh)
        changed = []
        for rel, old in data["files"].items():
            with open(os.path.join(VENDOR, crate, rel), "rb") as fh:
                new = hashlib.sha256(fh.read()).hexdigest()
            if new != old:
                data["files"][rel] = new
                changed.append(rel)
        if changed:
            with open(cj, "w", encoding="utf-8") as fh:
                json.dump(data, fh, separators=(",", ":"))
            print(f"   refreshed checksums in {crate}: {', '.join(changed)}")


def main():
    if not os.path.isdir(VENDOR):
        sys.exit("vendor/ not found; run from src/rust after cargo vendor")
    patches = sorted(glob.glob(os.path.join(PATCHES, "*.patch")))
    if not patches:
        print("   no vendor patches")
        return
    for path in patches:
        name = os.path.basename(path)
        print(f"   applying {name}")
        with open(path, "rb") as fh:
            res = subprocess.run(
                ["patch", "-p1", "-d", VENDOR, "--no-backup-if-mismatch"],
                stdin=fh,
            )
        if res.returncode != 0:
            sys.exit(
                f"ERROR: {name} does not apply. If upstream fixed the issue, "
                "remove the patch from tools/vendor-patches and run again."
            )
    refresh_checksums()


if __name__ == "__main__":
    main()
