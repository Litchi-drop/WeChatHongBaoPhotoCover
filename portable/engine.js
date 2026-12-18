"use strict";

// Browser-only implementation of the workbench interface in web/server.js.
// Rules and sample bytes are embedded by build.py. No fetch, server or file paths.
const engine = (() => {
  const rules = JSON.parse(document.getElementById("cover-rules").textContent);
  const { width: w, height: h, max_bytes } = rules.canvas;

  function bytes(binary) {
    const result = new Uint8Array(binary.length);
    for (let i = 0; i < result.length; i++) result[i] = binary.charCodeAt(i);
    return result;
  }

  function example(name) {
    const button = Array.from(document.querySelectorAll("[data-example]")).find(
      (el) => el.dataset.example === name,
    );
    const data = button.querySelector("img").getAttribute("src").split(",")[1];
    return bytes(atob(data));
  }

  // A copied image may have an empty or misleading MIME type on a new computer.
  async function formatOf(file) {
    const head = new Uint8Array(await file.slice(0, 12).arrayBuffer());
    const signature = String.fromCharCode(...head);
    if (signature.startsWith("\xff\xd8\xff")) return "JPEG";
    if (signature.startsWith("\x89PNG\r\n\x1a\n")) return "PNG";
    if (signature.startsWith("BM")) return "BMP";
    if (signature.startsWith("RIFF") && signature.slice(8) === "WEBP") return "WEBP";
    throw Error("无法读取图片，请选择 JPEG、PNG、WebP 或 BMP 文件。");
  }

  async function decode(file) {
    const img = new Image();
    const url = URL.createObjectURL(file);
    try {
      img.src = url;
      await img.decode();
      return img;
    } catch {
      throw Error("无法读取图片，请检查文件是否损坏。");
    } finally {
      URL.revokeObjectURL(url);
    }
  }

  function context(width, height) {
    const canvas = document.createElement("canvas");
    canvas.width = width;
    canvas.height = height;
    const ctx = canvas.getContext("2d", { alpha: false });
    if (!ctx) throw Error("浏览器无法创建画布，请检查图片尺寸或更换浏览器。");
    return ctx;
  }

  function fit(img) {
    const ctx = context(w, h);
    const scale = Math.max(w / img.naturalWidth, h / img.naturalHeight);
    const sw = w / scale,
      sh = h / scale;
    ctx.imageSmoothingQuality = "high";
    ctx.drawImage(img, (img.naturalWidth - sw) / 2, (img.naturalHeight - sh) / 2, sw, sh, 0, 0, w, h);
    return ctx;
  }

  async function check(file) {
    const format = await formatOf(file);
    const img = await decode(file);
    const width = img.naturalWidth,
      height = img.naturalHeight;
    const problems = [];
    if (width !== w || height !== h) problems.push("size");
    if (format !== "JPEG") problems.push("format");
    if (file.size > max_bytes) problems.push("bytes");
    const pixels = fit(img).getImageData(0, 0, w, h).data;
    const composition = analyzePixels(pixels, width, height, rules);
    return {
      passed: composition.issues.length === 0,
      upload_ready: problems.length === 0,
      hard: { path: "", width, height, bytes: file.size, format, problems },
      composition,
    };
  }

  function jpeg(canvas, quality) {
    return new Promise((resolve, reject) => {
      canvas.toBlob(
        (blob) => {
          if (blob?.type === "image/jpeg" && blob.size > 0) resolve(blob);
          else reject(Error("浏览器无法导出 JPEG。请检查可用内存或改用其他浏览器。"));
        },
        "image/jpeg",
        quality / 100,
      );
    });
  }

  async function exportCover(file) {
    const { canvas } = fit(await decode(file));
    // On this fixed-size canvas, avoid waiting for a throttled toBlob idle
    // callback at every quality level. Keep full-resolution watermarks async.
    const prefix = "data:image/jpeg;base64,";
    function encode(quality) {
      const url = canvas.toDataURL("image/jpeg", quality / 100);
      if (!url.startsWith(prefix)) throw Error("当前浏览器不支持 JPEG 导出。");
      return atob(url.slice(prefix.length));
    }
    const highest = encode(95);
    if (highest.length <= max_bytes) return new Blob([bytes(highest)], { type: "image/jpeg" });
    let low = 20,
      high = 94,
      best = null;
    while (low <= high) {
      await new Promise((resolve) => setTimeout(resolve, 0));
      const quality = Math.floor((low + high) / 2);
      const candidate = encode(quality);
      if (candidate.length <= max_bytes) {
        best = candidate;
        low = quality + 1;
      } else high = quality - 1;
    }
    if (!best) throw Error("压缩后仍超过体积上限，请简化画面后重试。");
    return new Blob([bytes(best)], { type: "image/jpeg" });
  }

  const font = (size) => size + 'px "PingFang SC","Microsoft YaHei",sans-serif';

  async function watermark(file, { text, style, level }) {
    const img = await decode(file);
    const w = img.naturalWidth,
      h = img.naturalHeight;
    const ctx = context(w, h);
    ctx.drawImage(img, 0, 0);
    const { angle, styles, levels } = rules.watermark;
    const { color, boost } = styles[style];
    const { size_div, opacity, row_gap } = levels[level];
    let size = Math.max(18, Math.floor(w / size_div));
    ctx.font = font(size);
    while (size > 12 && ctx.measureText(text).width > w * 0.9) {
      size = Math.floor(size * 0.85);
      ctx.font = font(size);
    }
    // Render a repeating two-row tile instead of allocating a rotated full-size image.
    const textWidth = Math.ceil(ctx.measureText(text).width);
    const dx = textWidth + Math.ceil(size * 1.6),
      dy = Math.ceil(Math.max(size * row_gap, size + 8));
    const tile = document.createElement("canvas");
    tile.width = dx;
    tile.height = dy * 2;
    const mark = tile.getContext("2d");
    if (!mark || textWidth === 0) throw Error("无法绘制水印，请使用可见文字。");
    mark.font = font(size);
    mark.textBaseline = "middle";
    mark.fillStyle = "rgb(" + color.join(",") + ")";
    for (const [x, y] of [
      [0, dy / 2],
      [-dx / 2, dy * 1.5],
      [dx / 2, dy * 1.5],
    ])
      mark.fillText(text, x, y);
    const pattern = ctx.createPattern(tile, "repeat");
    if (!pattern) throw Error("无法创建水印，请缩小图片后重试。");
    ctx.translate(w / 2, h / 2);
    ctx.rotate((-angle * Math.PI) / 180);
    ctx.translate(-textWidth / 2, -dy / 2);
    ctx.fillStyle = pattern;
    ctx.globalAlpha = Math.min(0.95, opacity + boost);
    const reach = Math.ceil(Math.hypot(w, h) / 2) + Math.max(dx, dy);
    ctx.fillRect(-reach, -reach, reach * 2, reach * 2);
    return jpeg(ctx.canvas, 92);
  }

  // Draw a schematic proof at export resolution, independent of screen size or zoom.
  async function proof(file, greeting) {
    const source = fit(await decode(file)).canvas;
    const p = rules.preview;
    const { sheet_pad: pad, card_height: card } = p;
    const ctx = context(w * 2 + pad * 3, card + pad * 2);
    ctx.fillStyle = "#121216";
    ctx.fillRect(0, 0, ctx.canvas.width, ctx.canvas.height);
    ctx.translate(pad, pad);
    const label = (text, y, size, color = "#fff", x = w / 2, max = w * 0.93) => {
      ctx.fillStyle = color;
      ctx.font = font(size);
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(text, x, y, max);
    };
    ctx.fillStyle = "#1d1e23";
    ctx.fillRect(0, 0, w, card);
    ctx.drawImage(source, 0, 0);
    const left = rules.horizontal.safe_left * w,
      right = rules.horizontal.safe_right * w;
    const safe = rules.zones.find((z) => z.id === "safe");
    for (const zone of rules.zones.filter((z) => z.forbidden)) {
      const y = zone.y0 * h,
        height = (zone.y1 - zone.y0) * h;
      ctx.fillStyle = zone.id === "ui_occlusion" ? "#994c20a6" : "#601818a6";
      ctx.fillRect(0, y, w, height);
      const range = Math.round(zone.y0 * 100) + "% – " + Math.round(zone.y1 * 100) + "%";
      label(range + "   " + zone.name_zh, y + height / 2, 29);
    }
    ctx.strokeStyle = "#80ffcd";
    ctx.lineWidth = 4;
    ctx.strokeRect(left, safe.y0 * h, right - left, (safe.y1 - safe.y0) * h);
    ctx.setLineDash([12, 8]);
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(left, rules.anchor_y * h);
    ctx.lineTo(right, rules.anchor_y * h);
    ctx.stroke();
    ctx.fillStyle = "#11684e";
    ctx.fillRect(w / 2 - 108, safe.y0 * h - 53, 216, 52);
    label("主体安全区", safe.y0 * h - 27, 26);
    label("安全区标尺 · 仅供预览", (card + h) / 2, 27, "#dedfe4");

    ctx.translate(w + pad, 0);
    ctx.fillStyle = p.lid_color;
    ctx.fillRect(0, 0, w, card);
    ctx.save();
    ctx.beginPath();
    ctx.ellipse(w / 2, 0, w * 0.96, h * 0.97, 0, 0, Math.PI);
    ctx.clip();
    ctx.drawImage(source, 0, 0);
    ctx.restore();
    const nickY = h * p.nickname_y;
    ctx.fillStyle = "#64a5a0";
    ctx.fillRect(w / 2 - 164, nickY - 26, 52, 52);
    label("小满 发的红包", nickY, 40, p.greeting_color, w / 2 + 40);
    label(greeting, h * p.greeting_y, 56, p.greeting_color);
    const coinY = p.button_y * h,
      radius = (p.button_diameter * w) / 2;
    ctx.setLineDash([]);
    ctx.beginPath();
    ctx.arc(w / 2, coinY, radius, 0, Math.PI * 2);
    ctx.fillStyle = p.button_gold;
    ctx.fill();
    ctx.strokeStyle = "#c99f5d";
    ctx.lineWidth = 4;
    ctx.stroke();
    label("開", coinY, 100, "#543e22");
    label("拆红包效果示意 · 仅供预览", card - 46, 24, "#ffebd9");
    return jpeg(ctx.canvas, 88);
  }

  return {
    label: "离线便携版",
    failure: "请用现代浏览器打开完整的 HTML 文件。",
    rules: () => rules,
    example,
    check,
    exportCover,
    proof,
    watermark,
  };
})();
