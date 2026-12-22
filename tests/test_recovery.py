import sqlite3
from unittest.mock import patch

import pytest

from eightseven22 import assurance


def test_interrupted_review(tmp_path):
    (tmp_path / "settings.py").write_text("DEBUG = True")
    (tmp_path / "other.py").write_text("pass")
    db = sqlite3.connect(":memory:")
    cache = assurance.ReviewCache(db)
    inspect = assurance.inspect_file

    def interrupt(name, lines, digest):
        if db.execute("SELECT count(*) FROM files_v1").fetchone()[0]:
            raise KeyboardInterrupt
        return inspect(name, lines, digest)

    with (
        patch.object(assurance, "inspect_file", interrupt),
        pytest.raises(KeyboardInterrupt),
    ):
        assurance.review(tmp_path, cache)
    with patch.object(assurance, "inspect_file", wraps=inspect) as called:
        resumed = assurance.review(tmp_path, cache)
        assert called.call_count == 1
    assert resumed == assurance.review(tmp_path)
    (tmp_path / "settings.py").write_text("DEBUG = False")
    assert not assurance.review(tmp_path, cache)["findings"]
    db.close()
