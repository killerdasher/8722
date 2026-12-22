from eightseven22.inventory import manifest_metadata


def test_inventory_only():
    npm = manifest_metadata(
        "package-lock.json",
        [
            '{"lockfileVersion":3,"packages":{"node_modules/a":{"version":"1.2.3","resolved":"private-url"}}}'
        ],
    )
    assert npm["declarations"] == [
        {"name": "a", "version": "1.2.3", "pointer": "/packages/node_modules~1a"}
    ]
    assert "private-url" not in str(npm)
    python = manifest_metadata(
        "pyproject.toml", ["[project]", 'dependencies=["foo==1.0", "bar>=2"]']
    )
    assert python["unsupported_entries"] == 1 and python["status"] == "incomplete"
    assert manifest_metadata("package-lock.json", ["[]"])["status"] == "incomplete"
