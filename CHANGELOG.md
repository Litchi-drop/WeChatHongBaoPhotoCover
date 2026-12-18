# Changelog

## 0.4.0

- Open the root `index.html` directly offline. It includes the checker, export tools, rules and both demo covers in a single file.
- Make the Windows shortcut open that file. The Python CLI and loopback server remain available for batch workflows and development.
- Check the committed HTML against the source and compare browser verdicts with Python on eleven fixtures, including the 43.4% regression.

## 0.3.0

- Compare a measured cover overlay with an interactive open-packet and detail preview. Edit the greeting, inspect the visual center and expand each check for guidance.
- Export a JPEG from the browser, recheck the actual encoded bytes and save the proof sheet or JSON report separately.
- Add local koi examples, dark mode, clipboard import and adjustable watermark previews.
- Use the same file diagnostics for the CLI and local web server.

- Run the full test suite using only synthetic fixtures included in the repository.
- Load the local source tree from the Windows launcher, even when another version is installed.
- Limit package data to the safe-zone configuration, local web page and type marker.

## 0.2.0 — 2026-12-02

The page is the product. Double-click `打开红包封面.bat`.

- Left side takes a picture. Right side shows the result.
- 质检图 runs the checker and draws the proof sheet.
- 水印图 takes one line of text and tiles it. The source file is not overwritten.
- Running the program with no arguments opens that page.

## 0.1.0 — 2026-12-01

First version of the checker as a package.

- `check` reports composition and whether the file is already an upload-ready JPEG
- `export` writes a 957×1278 JPEG at or under 500,000 bytes, plus a schematic proof sheet
- `watermark` tiles a proof mark. The default text is `PREVIEW ONLY`
- `demo` serves a loopback page that runs the same checker
- Numbers live in one YAML file
- The checker compensates for blur so that strokes starting at 43.4% are no longer misclassified as starting at 42.4%
