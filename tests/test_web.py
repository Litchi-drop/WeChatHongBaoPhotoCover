"""Exercise the bundled workbench over loopback, with no browser or external service."""
import json
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from io import BytesIO
from pathlib import Path
from threading import Thread

import pytest
from PIL import Image

from hongbao_cover import __version__, load_spec
from hongbao_cover.demo import _handler, check_bytes, export_bytes
from hongbao_cover.geometry import inspect_file


@pytest.fixture(scope="module")
def server():
    with ThreadingHTTPServer(("127.0.0.1", 0), _handler(load_spec())) as httpd:
        worker = Thread(target=httpd.serve_forever, daemon=True)
        worker.start()
        try:
            yield httpd.server_address
        finally:
            httpd.shutdown()
            worker.join()


def request(server, path, data=None, expected=200):
    conn = HTTPConnection(*server, timeout=10)
    try:
        conn.request("GET" if data is None else "POST", path, body=data)
        response = conn.getresponse()
        assert response.status == expected
        return response.read(), response.headers
    finally:
        conn.close()


def test_page_assets_and_rules(server):
    page, _ = request(server, "/")
    for name, mime in [
        ("app.js", "text/javascript"),
        ("server.js", "text/javascript"),
        ("style.css", "text/css"),
        ("mark.svg", "image/svg+xml"),
    ]:
        assert name.encode() in page
        data, headers = request(server, "/" + name)
        assert data and headers.get_content_type() == mime
    rules = json.loads(request(server, "/spec.json")[0])
    spec = load_spec()
    assert rules["app_version"] == __version__
    assert rules["preview"]["nickname_y"] == spec.nickname_y
    assert rules["preview"]["button_y"] == pytest.approx(spec.button_center_y / spec.height)
    assert rules["analysis"]["centroid_hi"] == spec.centroid_hi
    request(server, "/../demo.py", expected=404)


@pytest.mark.parametrize("name, passed", [("koi.jpg", True), ("koi-wide.jpg", False)])
def test_examples_are_checked_like_user_art(server, name, passed):
    source, headers = request(server, "/" + name)
    assert headers.get_content_type() == "image/jpeg"
    report = json.loads(request(server, "/check", source)[0])
    assert report["passed"] is passed
    assert report["upload_ready"] and not report["hard"]["problems"]
    if not passed:
        assert "subject_outside_x" in {i["code"] for i in report["composition"]["issues"]}
    jpeg, headers = request(server, "/export", source)
    assert headers.get_content_type() == "image/jpeg"
    result = check_bytes(jpeg)
    assert result["upload_ready"] and result["passed"] is passed


def test_file_and_http_report_same_problems(tmp_path: Path):
    source = tmp_path / "art.png"
    Image.new("RGB", (800, 800), "#b92017").save(source)
    data = source.read_bytes()
    report = check_bytes(data)
    assert report["hard"]["problems"] == inspect_file(source).problems == ["size", "format"]
    assert not report["upload_ready"]
    assert check_bytes(export_bytes(data))["upload_ready"]
    assert source.read_bytes() == data


def test_downloads_and_validation(server):
    source = request(server, "/koi.jpg")[0]
    proof, headers = request(server, "/proof?greeting=Lucky", source)
    assert headers["X-Passed"] == "1"
    with Image.open(BytesIO(proof)) as im:
        assert im.width > im.height
    mark, _ = request(server, "/watermark?text=TEST&style=white&level=light", source)
    with Image.open(BytesIO(mark)) as im:
        assert im.size == (load_spec().width, load_spec().height)
    for path in ["/check", "/proof", "/export", "/watermark"]:
        request(server, path, b"corrupt", expected=400)
    request(server, "/watermark?text=" + "x" * 49, source, expected=400)
    request(server, "/proof?greeting=" + "x" * 17, source, expected=400)
