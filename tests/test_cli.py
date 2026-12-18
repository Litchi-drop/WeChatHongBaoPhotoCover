import json
from pathlib import Path

from PIL import Image

from hongbao_cover.cli import main
from hongbao_cover.demo import check_bytes, proof_bytes, watermark_bytes
from tests.patterns import intrusion_top, safe_subject


def _png(path: Path, arr) -> Path:
    Image.fromarray(arr, mode="L").convert("RGB").save(path, format="PNG")
    return path


def test_check_exit_codes(tmp_path: Path, capsys):
    good = _png(tmp_path / "good.png", safe_subject())
    bad = _png(tmp_path / "bad.png", intrusion_top())
    assert main(["check", str(good), "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["passed"] is True
    assert payload["upload_ready"] is False
    assert main(["check", str(bad)]) == 1
    assert main(["check", str(good), "--strict"]) == 1


def test_spec_command():
    assert main(["spec"]) == 0


def test_readme_fixtures_keep_their_verdict():
    assert main(["check", "examples/good.png"]) == 0
    assert main(["check", "examples/bad.png"]) == 1


def test_export_keeps_external_artwork_outside_the_checkout(tmp_path: Path, monkeypatch):
    source = _png(tmp_path / "封面 01.png", safe_subject())
    original = source.read_bytes()
    work = tmp_path / "work"
    work.mkdir()
    monkeypatch.chdir(work)
    out = tmp_path / "ready"
    qc = tmp_path / "proofs"
    assert main(["export", str(source), "-o", str(out), "--qc-dir", str(qc)]) == 0
    assert main(["check", str(out / "封面 01.jpg"), "--strict"]) == 0
    assert (qc / "封面 01_QC.jpg").is_file()
    assert source.read_bytes() == original
    assert not list(work.iterdir())


def test_demo_bytes_use_the_same_verdict():
    image = Image.fromarray(safe_subject(), mode="L").convert("RGB")
    from io import BytesIO

    buf = BytesIO()
    image.save(buf, format="PNG")
    report = check_bytes(buf.getvalue())
    assert report["passed"] is True
    assert "crop_top" in {zone["id"] for zone in report["composition"]["zones"]}


def _png_bytes(arr) -> bytes:
    from io import BytesIO

    buf = BytesIO()
    Image.fromarray(arr, mode="L").convert("RGB").save(buf, format="PNG")
    return buf.getvalue()


def test_proof_bytes_is_the_qc_sheet():
    data, passed = proof_bytes(_png_bytes(safe_subject()))
    assert passed is True
    with Image.open(__import__("io").BytesIO(data)) as sheet:
        assert sheet.format == "JPEG"
        assert sheet.size[0] > sheet.size[1]
    bad, failed = proof_bytes(_png_bytes(intrusion_top()))
    assert failed is False
    assert bad[:2] == b"\xff\xd8"


def test_watermark_bytes_keeps_the_source_size():
    raw = _png_bytes(safe_subject())
    marked = watermark_bytes(raw, text="PREVIEW ONLY")
    with Image.open(__import__("io").BytesIO(raw)) as src, Image.open(__import__("io").BytesIO(marked)) as out:
        assert out.format == "JPEG"
        assert out.size == src.size
        assert out.tobytes() != src.convert("RGB").tobytes()
