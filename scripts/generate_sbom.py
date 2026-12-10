#!/usr/bin/env python3
"""Generate the CycloneDX runtime inventory for this documentation repository."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
BOM = ROOT / "sbom.cdx.json"
REPOSITORY = "sodejm/defcon-for-n00bs"
ROOT_REF = f"repository:{REPOSITORY}"
MAINTENANCE_FILES = {
    ".github/workflows/sbom.yml",
    "sbom.cdx.json",
    "scripts/generate_sbom.py",
    'LICENSE',
    'contributors.txt',
    'defcon-for-n00bs.txt',
    'essential/air_travel.txt',
    'essential/clothing.txt',
    'essential/do_and_dont.txt',
    'essential/health.txt',
    'essential/securing_network_communications.txt',
    'essential/securing_your_tech.txt',
    'essential/supplies.txt',
    'images/secure_laptop_wifi.jpg',
    'images/wwan_prepaid_hotspot_vpn.jpg',
    'suggested_reading.txt',
    'tips_and_tricks/README_tips.txt',
    'tips_and_tricks/detecting_room_intruders.txt',
}


def check_inventory_scope():
    tracked = subprocess.check_output(["git", "ls-files", "--stage", "-z"], cwd=ROOT)
    unexpected = []
    for record in tracked.split(b"\0"):
        if not record:
            continue
        metadata, path = record.split(b"\t", 1)
        mode, _, stage = metadata.split()
        name = os.fsdecode(path)
        is_documentation = name.endswith(".md")
        is_regular_tracked_file = mode == b"100644" and stage == b"0"
        if not (is_regular_tracked_file and (is_documentation or name in MAINTENANCE_FILES)):
            unexpected.append(name)

    if unexpected:
        raise ValueError(
            "The documentation-only inventory cannot cover these tracked paths:\n"
            + "\n".join(f"  {name!r}" for name in unexpected)
            + "\nUpdate the generator and SBOM to cover new software and dependencies."
        )


def generate_bom():
    bom = {
        "$schema": "https://cyclonedx.org/schema/bom-1.6.schema.json",
        "bomFormat": "CycloneDX",
        "specVersion": "1.6",
        "version": 1,
        "metadata": {
            "component": {
                "type": "data",
                "bom-ref": ROOT_REF,
                "name": "DEF CON for N00bs repository",
                "description": "Conference guide and images with no software runtime.",
                "externalReferences": [
                    {"type": "vcs", "url": f"https://github.com/{REPOSITORY}"},
                ],
            },
        },
        "components": [],
        "dependencies": [{"ref": ROOT_REF, "dependsOn": []}],
    }
    return (json.dumps(bom, indent=2) + "\n").encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check the committed SBOM.")
    args = parser.parse_args()

    try:
        check_inventory_scope()
        expected = generate_bom()
        if not args.check:
            BOM.write_bytes(expected)
        elif not BOM.is_file() or BOM.read_bytes() != expected:
            raise ValueError("sbom.cdx.json is missing or stale. Run python3 scripts/generate_sbom.py.")
    except (OSError, subprocess.CalledProcessError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1

    print(f"{BOM.name} {'is current' if args.check else 'generated'} (0 runtime components).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
