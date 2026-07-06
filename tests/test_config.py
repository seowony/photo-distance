"""Tests for the config layer (Phase 0, task 0.3)."""

import pytest

from photodist.config import FieldDef, load_bands, load_fields


def test_load_pilot_fields_from_repo_config():
    fields = load_fields("configs/pilot_fields.yaml")
    names = {f.name for f in fields}
    assert {"low_ext", "mid_ext", "high_ext"} <= names
    for f in fields:
        assert 0.0 <= f.l < 360.0
        assert -90.0 <= f.b <= 90.0
        assert f.radius > 0


def test_field_validation_rejects_bad_latitude():
    with pytest.raises(ValueError):
        FieldDef(name="bad", l=10.0, b=120.0, radius=1.0)


def test_load_bands_has_expected_catalogs():
    cats = load_bands("configs/bands.yaml")
    assert {"smss_dr4", "gaia_dr3", "tmass", "catwise2020"} <= set(cats)
    assert cats["smss_dr4"]["bands"]["u"]["depth_10sig"] == 18.6


def test_malformed_yaml_raises(tmp_path):
    p = tmp_path / "bad.yaml"
    p.write_text("not_fields: []\n", encoding="utf-8")
    with pytest.raises(ValueError):
        load_fields(p)
