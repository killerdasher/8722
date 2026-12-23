import json
import sys

from eightseven22.cli import main
from eightseven22.core import load


def test_bundle_on_second_store(tmp_path, monkeypatch, capsys):
    origin, recipient = tmp_path / "origin", tmp_path / "recipient"

    def run(store, *args, code=0):
        monkeypatch.setattr(
            sys, "argv", ["8722", "--store", str(store), *map(str, args)]
        )
        assert main() == code
        output = capsys.readouterr().out
        return json.loads(output) if output else {}

    ids = []
    for name in ("one", "two"):
        path = tmp_path / f"{name}.txt"
        path.write_text("Shared observation", encoding="utf8")
        ids.append(run(origin, "research", "--from-file", path)["run_id"])
    root = run(
        origin,
        "dossier",
        "--question",
        "Which documents repeat this observation?",
        *ids,
    )["run_id"]
    file = tmp_path / "bundle.json"
    run(origin, "pack", root, "--output", file)
    data = json.loads(file.read_bytes())
    for change in ("missing", "edited", "extra", "wrong-root"):
        altered = json.loads(file.read_bytes())
        if change == "missing":
            del altered["records"][ids[0]]
        elif change == "edited":
            altered["records"][ids[1]]["title"] = "revised"
        elif change == "extra":
            altered["records"]["unexpected"] = {}
        else:
            altered["root"] = ids[0]
        bad = tmp_path / "invalid.json"
        bad.write_text(json.dumps(altered))
        run(recipient, "unpack", bad, "--expected-id", root, code=2)
        assert not recipient.exists()
    for _ in range(2):
        assert (
            run(recipient, "unpack", file, "--expected-id", root)["verified_records"]
            == 3
        )
    for identifier, case in data["records"].items():
        assert load(recipient, identifier) == case
    assert any(
        row["duplicate_content_or_origin"] for row in load(recipient, root)["sources"]
    )


def test_locked_dependencies_and_ci(tmp_path, monkeypatch, capsys):
    project = tmp_path / "project"
    project.mkdir()
    store = tmp_path / "cases"

    def run(*args, code=0):
        monkeypatch.setattr(
            sys, "argv", ["8722", "--store", str(store), *map(str, args)]
        )
        assert main() == code
        return json.loads(capsys.readouterr().out)

    path = project / "package-lock.json"

    def write_lock(version):
        path.write_text(
            json.dumps(
                {
                    "lockfileVersion": 3,
                    "packages": {"node_modules/lodash": {"version": version}},
                }
            )
        )

    write_lock("4.17.21")
    baseline = run("review", project)["run_id"]
    assert run("compare", baseline, baseline, "--ci")["added"] == 0
    write_lock("4.17.20")
    (project / "uv.lock").write_text(
        'version=1\n[[package]]\nname="requests"\nversion="2.31.0"\nsource={registry="https://pypi.org/simple"}'
    )
    current = run("review", project)["run_id"]
    summary = run("compare", baseline, current, "--ci", code=1)
    assert summary["added"] == 3 and summary["complete"]
    assert {f["pointer"] for f in summary["details"]["added"]} == {
        "/packages/node_modules~1lodash",
        "package[0]",
    }
    results = run("report", current, "--format", "sarif")["runs"][0]["results"]
    assert all("region" not in r["locations"][0]["physicalLocation"] for r in results)
    write_lock("4.17.21-beta.1")
    prerelease = run("review", project)["run_id"]
    assert len(run("report", prerelease)["findings"]) == 3
    write_lock("4.17.21-beta.01")
    partial = run("review", project)["run_id"]
    assert not run("compare", current, partial, "--ci", code=2)["complete"]
