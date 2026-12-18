import pytest
from PIL import Image

from hongbao_cover.geometry import analyze_image
from tests.patterns import edge_case, flat, intrusion_top, safe_subject


def test_flat_field_is_not_a_failure():
    report = analyze_image(Image.fromarray(flat(), mode="L"))
    assert report.passed
    assert report.subject is None
    assert any(item.code == "no_subject" for item in report.hints)


def test_subject_in_the_safe_zone_passes():
    report = analyze_image(Image.fromarray(safe_subject(), mode="L"))
    assert report.passed, [item.code for item in report.issues]
    assert report.subject is not None
    assert report.subject.y0 >= 0.43
    assert report.subject.y1 <= 0.80


def test_strokes_in_the_header_fail():
    report = analyze_image(Image.fromarray(intrusion_top(), mode="L"))
    assert not report.passed
    assert any(item.code == "forbidden_intrusion" and item.zone_id == "crop_top" for item in report.issues)


def test_pattern_alone_does_not_fail_a_forbidden_band():
    report = analyze_image(Image.fromarray(safe_subject(), mode="L"))
    crop = next(zone for zone in report.zones if zone.id == "crop_top")
    assert crop.fine_mean > 5
    assert crop.coarse_max < 8


@pytest.mark.parametrize(
    "pattern, expected",
    [(flat, True), (safe_subject, True), (intrusion_top, False), (lambda: edge_case(0.40), False)],
    ids=["flat", "safe", "top", "at_40"],
)
def test_reference_verdicts(pattern, expected):
    """Preserve baseline verdicts with the same RGB inputs as the original checks."""
    image = Image.fromarray(pattern()).convert("RGB")
    assert analyze_image(image).passed is expected


def test_blur_halo_does_not_condemn_a_43_percent_edge():
    """High-contrast ink at 43.4% used to be measured at 42.4% and failed.

    Pull the box in by one blur radius before the safe-zone comparison.
    A subject that actually starts at 40% must keep failing.
    """
    low = analyze_image(Image.fromarray(edge_case(0.40), mode="L"))
    borderline = analyze_image(Image.fromarray(edge_case(0.434), mode="L"))
    assert not low.passed
    assert any(item.zone_id == "ui_occlusion" for item in low.issues)
    assert borderline.passed, [item.code + ":" + item.zone_id for item in borderline.issues]
    assert borderline.subject is not None
    assert abs(borderline.subject.y0 - 0.434) < 0.012
