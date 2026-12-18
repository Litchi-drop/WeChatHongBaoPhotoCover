"""Text and JSON renderings of a check. The verdict itself lives in geometry.py."""

from __future__ import annotations

import json
from typing import Any

from hongbao_cover.geometry import CheckResult, Finding
from hongbao_cover.spec import Spec


_ZH = {
    "forbidden_intrusion": "禁区里有主体或文字，不只是底纹",
    "subject_outside_y": "主体超出纵向安全区（45%–78%，容差 2%）",
    "subject_outside_x": "主体超出左右边距（12%–88%）",
    "no_subject": "没有检出够强的主体。极简稿或极细的字会这样，要看预览图",
    "centroid_off": "重心离 61% 锚点较远（只提示，不因此失败）",
    "aspect": "原图不是 3:4，导出时会居中裁切，构图会变",
}
_EN = {
    "forbidden_intrusion": "subject or type in a forbidden band, not just pattern",
    "subject_outside_y": "subject is outside the vertical safe zone (45%–78%, 2% tolerance)",
    "subject_outside_x": "subject is outside the side margins (12%–88%)",
    "no_subject": "no subject strong enough to measure; check the preview if the design is very quiet",
    "centroid_off": "centroid is far from the 61% anchor (hint only, not a failure)",
    "aspect": "source is not 3:4; export will center-crop it and the composition will change",
}


def _line(finding: Finding, lang: str, spec: Spec) -> str:
    table = _ZH if lang == "zh" else _EN
    text = table[finding.code]
    if finding.code == "forbidden_intrusion":
        zone = next(item for item in spec.zones if item.id == finding.zone_id)
        name = zone.name_zh if lang == "zh" else zone.name_en
        return f"{text}: {name} ({finding.value:.1f} ≥ {finding.limit:.0f})"
    if finding.code == "subject_outside_y":
        return f"{text}: Y {finding.value * 100:.1f}%–{finding.limit * 100:.1f}%"
    if finding.code == "subject_outside_x":
        return f"{text}: X {finding.value * 100:.1f}%–{finding.limit * 100:.1f}%"
    if finding.code == "centroid_off":
        return f"{text}: {finding.value * 100:.1f}%"
    if finding.code == "aspect":
        return f"{text}: {finding.value * 100:.1f}%"
    return text


def format_result(result: CheckResult, spec: Spec, lang: str = "zh", strict: bool = False) -> str:
    hard = result.hard
    comp = result.composition
    passed = comp.passed and (hard.upload_ready if strict else True)
    if lang == "zh":
        lines = [
            f"构图      {'通过' if comp.passed else '不通过'}",
            f"上传规格  {'已满足' if hard.upload_ready else '还不是成品'}",
            f"文件      {hard.width}×{hard.height} {hard.format}  {hard.nbytes:,} 字节",
        ]
        if not hard.upload_ready:
            lines.append("          成品要 957×1278 JPEG，且不超过 500,000 字节。用 export。")
        if comp.subject:
            box = comp.subject
            lines.append(
                f"主体      Y {box.y0 * 100:.1f}%–{box.y1 * 100:.1f}%    "
                f"X {box.x0 * 100:.1f}%–{box.x1 * 100:.1f}%"
            )
        lines.append(f"重心      {comp.centroid * 100:.1f}%（锚点 {spec.anchor_y * 100:.0f}%）")
        lines.append("分区      粗对比")
        for zone in comp.zones:
            flag = "禁区" if zone.forbidden else "    "
            state = "侵入" if any(
                item.code == "forbidden_intrusion" and item.zone_id == zone.id for item in comp.issues
            ) else "    "
            lines.append(f"  {flag} {state}  {zone.coarse_max:6.1f}  {zone.name_zh}")
    else:
        lines = [
            f"composition  {'PASS' if comp.passed else 'FAIL'}",
            f"upload file  {'ready' if hard.upload_ready else 'not yet'}",
            f"file         {hard.width}x{hard.height} {hard.format}  {hard.nbytes:,} bytes",
        ]
        if not hard.upload_ready:
            lines.append("             need 957x1278 JPEG at or under 500,000 bytes. Run export.")
        if comp.subject:
            box = comp.subject
            lines.append(
                f"subject      Y {box.y0 * 100:.1f}%-{box.y1 * 100:.1f}%    "
                f"X {box.x0 * 100:.1f}%-{box.x1 * 100:.1f}%"
            )
        lines.append(f"centroid     {comp.centroid * 100:.1f}% (anchor {spec.anchor_y * 100:.0f}%)")
        lines.append("zones        coarse max")
        for zone in comp.zones:
            flag = "forbid" if zone.forbidden else "      "
            state = "HIT " if any(
                item.code == "forbidden_intrusion" and item.zone_id == zone.id for item in comp.issues
            ) else "    "
            lines.append(f"  {flag} {state}  {zone.coarse_max:6.1f}  {zone.name_en}")

    if comp.issues:
        lines.append("问题" if lang == "zh" else "problems")
        lines.extend(f"  - {_line(item, lang, spec)}" for item in comp.issues)
    if comp.hints:
        lines.append("提示" if lang == "zh" else "hints")
        lines.extend(f"  - {_line(item, lang, spec)}" for item in comp.hints)
    if strict and not hard.upload_ready:
        lines.append("严格模式：这份文件本身还不能上传。" if lang == "zh" else "strict: this file is not upload-ready.")
        passed = False
    lines.append("结论      " + ("通过" if passed else "不通过") if lang == "zh" else "verdict      " + ("PASS" if passed else "FAIL"))
    return "\n".join(lines)


def result_to_dict(result: CheckResult) -> dict[str, Any]:
    comp = result.composition
    hard = result.hard
    subject = None
    if comp.subject:
        box = comp.subject
        subject = {
            "top": box.top,
            "bottom": box.bottom,
            "left": box.left,
            "right": box.right,
            "y0": box.y0,
            "y1": box.y1,
            "x0": box.x0,
            "x1": box.x1,
        }
    return {
        "passed": comp.passed,
        "upload_ready": hard.upload_ready,
        "hard": {
            "path": hard.path,
            "width": hard.width,
            "height": hard.height,
            "bytes": hard.nbytes,
            "format": hard.format,
            "problems": hard.problems,
        },
        "composition": {
            "source_width": comp.width,
            "source_height": comp.height,
            "ratio_deviation": comp.ratio_deviation,
            "centroid": comp.centroid,
            "subject": subject,
            "issues": [
                {"code": item.code, "zone_id": item.zone_id, "value": item.value, "limit": item.limit}
                for item in comp.issues
            ],
            "hints": [
                {"code": item.code, "value": item.value} for item in comp.hints
            ],
            "zones": [
                {
                    "id": zone.id,
                    "forbidden": zone.forbidden,
                    "coarse_max": zone.coarse_max,
                    "fine_mean": zone.fine_mean,
                    "y0": zone.y0,
                    "y1": zone.y1,
                }
                for zone in comp.zones
            ],
        },
    }


def dumps_result(result: CheckResult) -> str:
    return json.dumps(result_to_dict(result), ensure_ascii=False, indent=2)
