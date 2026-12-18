from pathlib import Path

from PIL import Image

from hongbao_cover.export import export_cover
from hongbao_cover.preview import proof_sheet
from hongbao_cover.spec import load_spec
from hongbao_cover.watermark import apply_watermark
from tests.patterns import safe_subject


def test_export_meets_the_upload_cap(tmp_path: Path):
    spec = load_spec()
    image = Image.fromarray(safe_subject(), mode="L").convert("RGB")
    dest = tmp_path / "cover.jpg"
    nbytes, quality = export_cover(image, dest, spec)
    assert dest.stat().st_size == nbytes
    assert nbytes <= spec.max_bytes
    assert 20 <= quality <= 95
    with Image.open(dest) as saved:
        assert saved.size == (spec.width, spec.height)
        assert saved.format == "JPEG"


def test_proof_sheet_is_a_pair():
    spec = load_spec()
    image = Image.fromarray(safe_subject(), mode="L").convert("RGB")
    sheet = proof_sheet(image, spec=spec)
    pad = spec.sheet_pad
    assert sheet.size == (spec.width * 2 + pad * 3, spec.sheet_card_height + pad * 2)


def test_watermark_does_not_match_the_source():
    image = Image.new("RGB", (320, 480), (120, 20, 24))
    marked = apply_watermark(image, text="PREVIEW ONLY", style="white", level="medium")
    assert marked.size == image.size
    assert marked.tobytes() != image.tobytes()
