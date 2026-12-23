"""Bundle an already-built wheel, local demo and a runtime CycloneDX SBOM."""

import hashlib
import json
import tomllib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

root = Path(__file__).resolve().parents[1]
dist = root / "dist"
version = tomllib.loads((root / "pyproject.toml").read_text())["project"]["version"]
wheel = dist / f"8722-{version}-py3-none-any.whl"
digest = hashlib.sha256(wheel.read_bytes()).hexdigest()
component = {
    "type": "application",
    "name": "8722",
    "version": version,
    "purl": f"pkg:pypi/8722@{version}",
    "bom-ref": "workbench",
    "licenses": [{"license": {"id": "Apache-2.0"}}],
    "hashes": [{"alg": "SHA-256", "content": digest}],
}
sbom = {
    "bomFormat": "CycloneDX",
    "specVersion": "1.5",
    "version": 1,
    "metadata": {"component": component},
    "components": [
        {
            "type": "data",
            "name": "Selected PyPI and npm advisory snapshot",
            "bom-ref": "snapshot",
            "hashes": [
                {
                    "alg": "SHA-256",
                    "content": hashlib.sha256(
                        (root / "eightseven22/advisory.json").read_bytes()
                    ).hexdigest(),
                }
            ],
            "licenses": [{"license": {"id": "CC-BY-4.0"}}],
        }
    ],
    "dependencies": [{"ref": "workbench", "dependsOn": ["snapshot"]}],
}
bom = dist / "sbom.cdx.json"
bom.write_text(json.dumps(sbom, indent=2) + "\n", encoding="utf8")
archive = dist / f"8722-{version}-offline.zip"
with ZipFile(archive, "w", compression=ZIP_DEFLATED) as bundle:
    for path in (
        wheel,
        bom,
        root / "LICENSE",
        root / "NOTICE",
        root / "README.md",
        root / "fixtures/negative/settings.py",
        root / "fixtures/positive/settings.py",
        root / "skills/8722-review/SKILL.md",
        root / "examples/8722.toml",
        root / "SECURITY.md",
        root / "CHANGELOG.md",
        root / "docs/architecture.md",
        root / "docs/pilot.md",
        root / "docs/assurance.md",
        root / "docs/checkpoint.md",
        root / "docs/comparison.md",
        root / "docs/demo.html",
        root / "docs/demo.png",
        root / "docs/market-review.md",
        root / "docs/research-method.md",
        root / "docs/review-2026-12-23.md",
        root / "docs/skill-install.md",
        root / "docs/source-registry.md",
        root / "docs/upstream-observations.md",
    ):
        if path.resolve(strict=True) != path or not path.is_file():
            raise ValueError("invalid release input")
        bundle.write(path, path.relative_to(root).as_posix())
checks = [wheel, bom, archive]
(dist / "SHA256SUMS").write_text(
    "".join(
        f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in checks
    ),
    encoding="ascii",
)
