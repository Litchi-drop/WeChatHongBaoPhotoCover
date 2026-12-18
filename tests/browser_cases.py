"""Create inputs and reference reports for portable.cjs, outside the repository."""

import json
from pathlib import Path
import sys

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from hongbao_cover.demo import check_bytes
from patterns import edge_case, flat, intrusion_top, safe_subject, save


def main(folder: Path):
    web = ROOT / "src" / "hongbao_cover" / "web"
    examples = ROOT / "examples"
    cases = [web / "koi.jpg", web / "koi-wide.jpg", examples / "good.png", examples / "bad.png"]
    for name, pixels in [
        ("flat", flat()), ("safe", safe_subject()), ("top", intrusion_top()),
        ("too-high", edge_case(0.40)), ("borderline", edge_case(0.434)),
    ]:
        cases.append(save(pixels, folder / f"{name}.png"))
    for suffix in ["webp", "bmp"]:
        path = folder / f"converted.{suffix}"
        Image.fromarray(safe_subject()).convert("RGB").save(path, lossless=True)
        cases.append(path)
    print(json.dumps({str(p): check_bytes(p.read_bytes()) for p in cases}))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
