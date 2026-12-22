import pytest

from eightseven22.policy import entry_limit


def test_config_can_only_tighten(tmp_path):
    p = tmp_path / "case.toml"
    for data in (
        "[review]\nmax_entries=5001",
        "[review]\nmax_entries=true",
        "[network]\nallow=true",
    ):
        p.write_text(data)
        with pytest.raises(ValueError):
            entry_limit(p)
    p.write_text("[review]\nmax_entries=50")
    assert entry_limit(p) == 50
