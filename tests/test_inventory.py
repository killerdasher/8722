import json

from eightseven22.assurance import review


def test_manifest_scope(tmp_path):
    (tmp_path / "requirements.txt").write_text(
        "# synthetic metadata\nDemo_Pkg==1.2  # pinned\n"
        "unresolved>=2\n-r elsewhere.txt\nhttps://example.invalid/private-input\n"
    )
    report = review(tmp_path)
    manifest = report["inventory"][0]["manifest"]
    assert manifest["declarations"] == [
        {"name": "demo-pkg", "version": "1.2", "line": 2}
    ]
    assert manifest["unsupported_lines"] == 3
    assert report["status"] == "incomplete"
    assert "private-input" not in json.dumps(report)


def test_empty_and_exact(tmp_path):
    requirements = tmp_path / "requirements.txt"
    requirements.write_text("# empty")
    assert review(tmp_path)["status"] == "incomplete"
    requirements.write_text("example==1.0")
    assert review(tmp_path)["status"] == "reviewed"
