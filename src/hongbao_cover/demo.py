"""Local workbench. Binds to loopback. Images never leave the machine."""

from __future__ import annotations

import json
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.resources import files
from io import BytesIO
from urllib.parse import parse_qs, urlparse

from PIL import Image, UnidentifiedImageError

from hongbao_cover import __version__
from hongbao_cover.export import encode_jpeg, fit_rgb
from hongbao_cover.geometry import CheckResult, analyze_image, inspect_image
from hongbao_cover.present import result_to_dict
from hongbao_cover.preview import proof_sheet
from hongbao_cover.spec import Spec, load_spec
from hongbao_cover.watermark import apply_watermark

_MAX_BYTES = 25_000_000
_WEB_FILES = {
    "/index.html": "text/html; charset=utf-8",
    "/style.css": "text/css; charset=utf-8",
    "/app.js": "text/javascript; charset=utf-8",
    "/server.js": "text/javascript; charset=utf-8",
    "/mark.svg": "image/svg+xml",
    "/koi.jpg": "image/jpeg",
    "/koi-wide.jpg": "image/jpeg",
}


def spec_payload(spec: Spec | None = None) -> dict:
    spec = spec or load_spec()
    return {
        "app_version": __version__,
        "max_input_bytes": _MAX_BYTES,
        "version": spec.version,
        "canvas": {"width": spec.width, "height": spec.height, "max_bytes": spec.max_bytes},
        "horizontal": {"safe_left": spec.safe_left, "safe_right": spec.safe_right},
        "anchor_y": spec.anchor_y,
        "watermark_text": spec.watermark_text,
        "default_greeting": spec.default_greeting,
        "preview": {
            "nickname_y": spec.nickname_y,
            "greeting_y": spec.greeting_y,
            "button_y": spec.button_center_y / spec.height,
            "button_diameter": 2 * spec.button_radius / spec.width,
            "card_height": spec.sheet_card_height,
            "lid_color": spec.lid_color,
        },
        "analysis": {
            "centroid_lo": spec.centroid_lo,
            "centroid_hi": spec.centroid_hi,
            "blur_radius": spec.blur_radius,
            "focal_cell_threshold": spec.focal_cell_threshold,
            "zone_focal_threshold": spec.zone_focal_threshold,
            "safe_y_tolerance": spec.safe_y_tolerance,
        },
        "zones": [
            {
                "id": zone.id,
                "name_zh": zone.name_zh,
                "name_en": zone.name_en,
                "y0": zone.y0,
                "y1": zone.y1,
                "forbidden": zone.forbidden,
                "note": zone.note,
            }
            for zone in spec.zones
        ],
    }


def _open_image(data: bytes) -> Image.Image:
    try:
        image = Image.open(BytesIO(data))
        image.load()
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as exc:
        raise ValueError("unreadable image") from exc
    return image


def check_bytes(data: bytes, spec: Spec | None = None) -> dict:
    spec = spec or load_spec()
    with _open_image(data) as image:
        composition = analyze_image(image, spec)
        hard = inspect_image(image, len(data), spec)
    return result_to_dict(CheckResult(hard=hard, composition=composition))


def export_bytes(data: bytes, spec: Spec | None = None) -> bytes:
    """Encode an upload copy in memory, leaving the user's file untouched."""
    spec = spec or load_spec()
    with _open_image(data) as image:
        fitted = fit_rgb(image, spec)
    return encode_jpeg(fitted, spec)[0]


def proof_bytes(data: bytes, greeting: str | None = None, spec: Spec | None = None) -> tuple[bytes, bool]:
    """QC sheet JPEG, and whether the composition passed."""
    spec = spec or load_spec()
    with _open_image(data) as image:
        composition = analyze_image(image, spec)
        sheet = proof_sheet(fit_rgb(image, spec), greeting, spec)
    buffer = BytesIO()
    sheet.save(buffer, format="JPEG", quality=88, optimize=True)
    return buffer.getvalue(), composition.passed


def watermark_bytes(
    data: bytes,
    text: str,
    style: str = "gold",
    level: str = "medium",
    spec: Spec | None = None,
) -> bytes:
    spec = spec or load_spec()
    if not text.strip():
        raise ValueError("watermark text is empty")
    with _open_image(data) as image:
        marked = apply_watermark(image, text=text, style=style, level=level, spec=spec)
    buffer = BytesIO()
    marked.save(buffer, format="JPEG", quality=92, optimize=True)
    return buffer.getvalue()


def _handler(spec: Spec):
    web = files("hongbao_cover").joinpath("web")
    payload = json.dumps(spec_payload(spec), ensure_ascii=False).encode("utf-8")

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt: str, *args) -> None:
            return

        def _send(self, code: int, body: bytes, content_type: str, extra: dict[str, str] | None = None) -> None:
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            for key, value in (extra or {}).items():
                self.send_header(key, value)
            self.end_headers()
            self.wfile.write(body)

        def _read_body(self) -> bytes | None:
            try:
                length = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                length = 0
            if length <= 0 or length > _MAX_BYTES:
                self._send(400, b'{"error":"bad length"}', "application/json")
                return None
            return self.rfile.read(length)

        def do_GET(self) -> None:  # noqa: N802
            path = urlparse(self.path).path
            if path == "/":
                path = "/index.html"
            if path in _WEB_FILES:
                self._send(200, web.joinpath(path[1:]).read_bytes(), _WEB_FILES[path])
            elif path == "/spec.json":
                self._send(200, payload, "application/json; charset=utf-8")
            else:
                self._send(404, b"not found", "text/plain; charset=utf-8")

        def do_POST(self) -> None:  # noqa: N802
            path = urlparse(self.path).path
            data = self._read_body()
            if data is None:
                return
            query = parse_qs(urlparse(self.path).query)
            try:
                if path == "/check":
                    body = json.dumps(check_bytes(data, spec), ensure_ascii=False).encode("utf-8")
                    self._send(200, body, "application/json; charset=utf-8")
                elif path == "/export":
                    self._send(200, export_bytes(data, spec), "image/jpeg")
                elif path == "/proof":
                    greeting = query.get("greeting", [None])[0]
                    if greeting and len(greeting) > 16:
                        raise ValueError("greeting too long")
                    jpeg, passed = proof_bytes(data, greeting, spec)
                    self._send(200, jpeg, "image/jpeg", {"X-Passed": "1" if passed else "0"})
                elif path == "/watermark":
                    text = query.get("text", [spec.watermark_text])[0]
                    if len(text) > 48:
                        raise ValueError("watermark too long")
                    style = query.get("style", ["gold"])[0]
                    level = query.get("level", ["medium"])[0]
                    jpeg = watermark_bytes(data, text, style, level, spec)
                    self._send(200, jpeg, "image/jpeg")
                else:
                    self._send(404, b"not found", "text/plain; charset=utf-8")
            except (ValueError, RuntimeError) as exc:
                message = json.dumps({"error": str(exc)}, ensure_ascii=False).encode("utf-8")
                self._send(400, message, "application/json; charset=utf-8")

    return Handler


def serve(port: int = 8765, open_browser: bool = True, spec: Spec | None = None) -> None:
    spec = spec or load_spec()
    server = None
    last_error: OSError | None = None
    for candidate in range(port, port + 10):
        try:
            server = ThreadingHTTPServer(("127.0.0.1", candidate), _handler(spec))
            port = candidate
            break
        except OSError as exc:
            last_error = exc
    if server is None:
        raise OSError(f"no free port from {port} to {port + 9}") from last_error
    url = f"http://127.0.0.1:{port}/"
    print(f"打开  {url}")
    print("图只在这台电脑上处理。关掉这个窗口，页面就停。")
    if open_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")
    finally:
        server.server_close()
