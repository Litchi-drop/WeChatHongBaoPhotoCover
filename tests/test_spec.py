from pathlib import Path

from hongbao_cover import __version__, load_spec


def test_zones_partition_the_frame():
    spec = load_spec()
    assert spec.zones[0].y0 == 0
    assert spec.zones[-1].y1 == 1
    for left, right in zip(spec.zones, spec.zones[1:]):
        assert left.y1 == right.y0
    forbidden = [zone.id for zone in spec.zones if zone.forbidden]
    assert forbidden == ["crop_top", "ui_occlusion", "open_arc"]


def test_open_button_meets_the_lid():
    spec = load_spec()
    lid = int(spec.height * 0.85)
    top = spec.button_center_y - spec.button_radius
    assert abs(top - lid) <= 2


def test_version_matches_pyproject():
    text = Path("pyproject.toml").read_text(encoding="utf-8")
    assert f'version = "{__version__}"' in text


def test_spec_is_the_file_in_the_package():
    spec = load_spec()
    assert (spec.width, spec.height, spec.max_bytes) == (957, 1278, 500_000)
    assert spec.anchor_y == 0.61
    assert spec.focal_cell_threshold == 12
    assert spec.zone_focal_threshold == 8
