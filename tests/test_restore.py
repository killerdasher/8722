import json

import pytest

from eightseven22.core import load, restore, save


def test_restore_validates_original_id(tmp_path):
    record = {"kind": "document", "schema": 1, "title": "تقرير"}
    identifier = save(tmp_path / "one", record)
    backup = tmp_path / "backup.json"
    backup.write_text(json.dumps(record), encoding="utf8")
    assert restore(tmp_path / "two", backup, identifier) == identifier
    assert load(tmp_path / "two", identifier) == record
    backup.write_text(json.dumps({**record, "title": "changed"}))
    with pytest.raises(ValueError):
        restore(tmp_path / "two", backup, identifier)
