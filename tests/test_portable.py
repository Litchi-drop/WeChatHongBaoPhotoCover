"""Guard the standalone file that users download from the repository."""

from html.parser import HTMLParser
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


class Assets(HTMLParser):
    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in {"src", "href", "srcset"}:
                assert value.startswith("data:image/"), (tag, key, value[:80])


def test_bundle_matches_sources():
    subprocess.run([sys.executable, "portable/build.py", "--check"], check=True, cwd=ROOT)


def test_standalone_file():
    page = (ROOT / "index.html").read_text(encoding="utf-8")
    parser = Assets()
    parser.feed(page)
    parser.close()
    assert "connect-src 'none'" in page
    assert "fetch(" not in page and "127.0.0.1" not in page
    assert page.count("data:image/jpeg;base64,") >= 2
    launcher = (ROOT / "打开红包封面.bat").read_text(encoding="ascii").lower()
    assert 'start "" "%~dp0index.html"' in launcher
    assert all(word not in launcher for word in ["python", "py -", "pip "])
