"""Command line. Library code does not print."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from hongbao_cover import __version__
from hongbao_cover.demo import serve
from hongbao_cover.export import export_cover
from hongbao_cover.geometry import check_image, iter_images
from hongbao_cover.present import dumps_result, format_result
from hongbao_cover.preview import write_proof
from hongbao_cover.spec import load_spec
from hongbao_cover.watermark import write_watermark
from PIL import Image


def _configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")


def _check(args: argparse.Namespace) -> int:
    spec = load_spec()
    path = Path(args.image)
    if not path.exists():
        print(f"找不到 {path}", file=sys.stderr)
        return 2
    files = iter_images(path)
    if not files:
        print("这个路径下没有能读的图", file=sys.stderr)
        return 2
    failed = False
    for image_path in files:
        result = check_image(image_path, spec)
        if args.json:
            print(dumps_result(result))
        else:
            if len(files) > 1:
                print(f"\n{image_path.name}")
            print(format_result(result, spec, lang=args.lang, strict=args.strict))
        bad = not result.composition.passed or (args.strict and not result.hard.upload_ready)
        failed = failed or bad
    return 1 if failed else 0


def _export(args: argparse.Namespace) -> int:
    spec = load_spec()
    path = Path(args.image)
    if not path.exists():
        print(f"找不到 {path}", file=sys.stderr)
        return 2
    files = iter_images(path)
    if not files:
        print("这个路径下没有能读的图", file=sys.stderr)
        return 2
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    qc = None if args.no_qc else Path(args.qc_dir)
    if qc is not None:
        qc.mkdir(parents=True, exist_ok=True)
    failed = False
    for image_path in files:
        try:
            with Image.open(image_path) as image:
                image.load()
                copied = image.copy()
            dest = out / f"{image_path.stem}.jpg"
            nbytes, quality = export_cover(copied, dest, spec)
            print(f"导出  {image_path.name}  ->  {dest.name}  {nbytes:,} 字节  Q={quality}")
            if qc is not None:
                sheet = qc / f"{image_path.stem}_QC.jpg"
                write_proof(copied, sheet, greeting=args.greeting, spec=spec)
                print(f"预览  {sheet}")
        except Exception as exc:  # one bad file should not kill the batch
            failed = True
            print(f"失败  {image_path.name}: {exc}", file=sys.stderr)
    return 1 if failed else 0


def _watermark(args: argparse.Namespace) -> int:
    spec = load_spec()
    path = Path(args.image)
    if not path.exists():
        print(f"找不到 {path}", file=sys.stderr)
        return 2
    files = iter_images(path)
    if not files:
        print("这个路径下没有能读的图", file=sys.stderr)
        return 2
    out = Path(args.output)
    styles = ["white", "gold"] if args.style == "both" else [args.style]
    for image_path in files:
        for style in styles:
            dest = out / f"{image_path.stem}_wm_{style}_{args.level}.jpg"
            write_watermark(
                image_path,
                dest,
                text=args.text,
                style=style,
                level=args.level,
                angle=args.angle,
                opacity=args.opacity,
                font_path=args.font,
                spec=spec,
            )
            print(f"水印  {dest}")
    return 0


def _spec(_: argparse.Namespace) -> int:
    spec = load_spec()
    print(f"hongbao-cover {__version__}  spec {spec.version}")
    print(f"canvas {spec.width}x{spec.height}  jpeg <= {spec.max_bytes}")
    print(f"anchor {spec.anchor_y}  x {spec.safe_left}-{spec.safe_right}")
    for zone in spec.zones:
        mark = "forbid" if zone.forbidden else "allow "
        print(f"  {mark}  {zone.y0:.2f}-{zone.y1:.2f}  {zone.id}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    spec = load_spec()
    parser = argparse.ArgumentParser(
        prog="hongbao-cover",
        description="Check and export WeChat red-packet cover artwork against the measured safe zone.",
    )
    parser.add_argument("--version", action="version", version=f"hongbao-cover {__version__}")
    sub = parser.add_subparsers(dest="cmd")

    check = sub.add_parser("check", help="composition verdict, plus whether the file is already upload-ready")
    check.add_argument("image")
    check.add_argument("--lang", choices=("zh", "en"), default="zh")
    check.add_argument("--strict", action="store_true", help="also fail when the file is not an upload-ready JPEG")
    check.add_argument("--json", action="store_true")
    check.set_defaults(func=_check)

    export = sub.add_parser("export", help="write a 957x1278 JPEG under 500KB, and a proof sheet")
    export.add_argument("image")
    export.add_argument("-o", "--output", default="dist")
    export.add_argument("--qc-dir", default="dist/qc")
    export.add_argument("--no-qc", action="store_true")
    export.add_argument("--greeting", default=spec.default_greeting)
    export.set_defaults(func=_export)

    mark = sub.add_parser("watermark", help="tile a proof watermark without touching the source")
    mark.add_argument("image")
    mark.add_argument("-o", "--output", default="dist/watermark")
    mark.add_argument("--text", default=spec.watermark_text)
    mark.add_argument("--style", choices=("gold", "white", "both"), default="gold")
    mark.add_argument("--level", choices=tuple(spec.levels), default="medium")
    mark.add_argument("--angle", type=float, default=None)
    mark.add_argument("--opacity", type=float, default=None)
    mark.add_argument("--font", default=None)
    mark.set_defaults(func=_watermark)

    demo = sub.add_parser("demo", help="open the local drag-and-drop checker")
    demo.add_argument("--port", type=int, default=8765)
    demo.add_argument("--no-open", action="store_true")
    demo.set_defaults(func=lambda args: serve(args.port, open_browser=not args.no_open) or 0)

    show = sub.add_parser("spec", help="print the numbers the checker is using")
    show.set_defaults(func=_spec)
    return parser


def main(argv: list[str] | None = None) -> int:
    _configure_stdio()
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "cmd", None):
        serve()
        return 0
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
