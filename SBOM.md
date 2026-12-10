# Software bill of materials

[`sbom.cdx.json`](sbom.cdx.json) is the CycloneDX 1.6 runtime inventory for
this repository. The repository contains a conference guide, images, and SBOM
maintenance tooling. It has no software runtime or dependency manifest, so the
inventory contains zero runtime components. Website hosting, runner tools, and
GitHub Actions are outside this inventory.

Run `python3 scripts/generate_sbom.py` to regenerate the BOM and
`python3 scripts/generate_sbom.py --check` to verify it. The **SBOM freshness**
CI job checks pull requests to `master`. It rejects a missing or stale BOM and
tracked files outside the documentation-only scope. When adding files outside
that scope, update the generator and inventory in the same pull request. Stage
new files before checking locally, since the check reads the Git index.
