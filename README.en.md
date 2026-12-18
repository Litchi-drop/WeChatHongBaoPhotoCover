# Hongbao Cover · 红包封面 Lab

[简体中文](README.md) · [Download ZIP](https://github.com/Litchi-drop/WeChatHongBaoPhotoCover/archive/refs/heads/main.zip) · [How it works](docs/spec.en.md) · [Contributing](CONTRIBUTING.md)

Check where a WeChat red-packet cover will be cropped or covered by the avatar, greeting and Open button. Preview the result locally and export a **957 × 1278 JPEG of at most 500,000 bytes**.

**One file, offline from the first launch.** Save the root [index.html](index.html) and open it in a modern browser. No Python, Node.js, server or installation is required.

This independent tool estimates the safe zone. WeChat makes the final review decision.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/workbench-dark.jpg" />
  <img src="docs/images/workbench.png" alt="Hongbao Cover workbench with a safe-zone overlay, interactive phone preview and five checks" width="100%" />
</picture>

**Try the two built-in koi covers.** Select the filename in the top left to switch from the balanced composition to a wider one. The same checker runs on each image. The wider artwork reaches into both side margins even though it meets every file requirement.

## Open the portable checker

1. On GitHub, use **Code → Download ZIP** and extract it. For a single file, open the root `index.html` in GitHub and choose **Download raw file**. Saving the GitHub viewer page will save the wrong HTML.
2. Double-click `index.html` in the root folder, or choose **Open with** and select a browser. The Windows shortcut `打开红包封面.bat` opens the same file.
3. Look for **离线便携版** in the footer. Copy just that HTML file to another computer or USB drive. It includes the demo images, icons, rules and code. You can rename it and keep the `.html` extension.

The interface is in Chinese. Click **导入封面**, drop an image or paste one from your clipboard. The workbench accepts a single JPEG, PNG, BMP or WebP up to 25 MB.

| Action | What you get |
| --- | --- |
| **对照** | A safe-zone overlay next to a simulated phone. Toggle the masks and subject bounds, zoom or pan. |
| **開** | A mock detail page. Use the pencil below the phone to preview your own greeting. |
| **检测报告** | Expand the five checks for measurements and fixes. Hover over the visual center to locate it on the cover. |
| **导出封面** | A new JPEG checked after cropping and compression. A warning appears if the subject is missing or outside the safe area. |
| **保存质检图** · **导出报告** | A separate proof sheet and a JSON report for the input. |
| **水印工具** | A gold or white watermark at three strengths. Hold the comparison button to inspect the original. |

The portable edition processes images in the browser and saves results through downloads. It requires JavaScript, Canvas and downloads for local files. File viewers, mobile apps and managed browsers can restrict these features. Chinese labels and watermarks use system fonts.

Both editions use the same safe-zone rules. Image orientation, color handling, resizing and JPEG encoding can vary. Inspect the exported image when a subject sits close to a boundary.

## Optional Python CLI and batch processing

For scripting and batch jobs, use Python 3.10 or later in a virtual environment at the repository root. After installation, `python -m hongbao_cover` also opens the Python workbench. That page sends images to the local process on `127.0.0.1`. Press Ctrl+C to stop it.

```bash
python -m pip install .
python -m hongbao_cover check examples/good.png --lang en
python -m hongbao_cover check examples/bad.png --json
python -m hongbao_cover export examples/good.png -o dist --qc-dir dist/qc
python -m hongbao_cover check dist/good.jpg --strict --lang en
```

- `check` evaluates composition. The synthetic good PNG passes with exit code 0. The bad PNG exits 1 because its subject is too high.
- `export` fits the image to the canvas. Upload `dist/good.jpg` after review. Use `dist/qc/good_QC.jpg` to inspect possible collisions.
- `--strict` checks both composition and the JPEG format, dimensions and byte limit. Run it again after cropping.
- Each command also accepts a directory of images. Set both `-o` and `--qc-dir` to keep the output and proof sheets in your chosen folders.

```bash
python -m hongbao_cover watermark examples/good.png --text "PREVIEW ONLY"
python -m hongbao_cover spec
```

## How it works

A box blur suppresses dense background texture. The checker measures the remaining contrast to estimate the subject's bounds. Hairline text may slip through, and a broad gradient may trigger a warning. Inspect the proof sheet before using the cover.

See [the measurement notes](docs/spec.en.md) and [the configuration](src/hongbao_cover/data/cover_spec.yaml) for the thresholds, their origin and the regression case at 43.4%.

## Development

```bash
python -m pip install -e ".[dev]"
python portable/build.py
python portable/build.py --check
python -m pytest
```

Regenerate and commit the root HTML when changing the workbench, rules or version. Tests use synthetic patterns and two AI-generated koi covers created for this demo. See [contributing](CONTRIBUTING.md) and the [release checklist](docs/publishing.md).

## License

[MIT](LICENSE) covers this software and its documentation. You retain the rights to your own artwork.
