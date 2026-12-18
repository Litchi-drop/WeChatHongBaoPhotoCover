"use strict";

const $ = (id) => document.getElementById(id);
const all = (selector) => document.querySelectorAll(selector);
const icons = {
  scan: "M8 3H5a2 2 0 0 0-2 2v3m13-5h3a2 2 0 0 1 2 2v3M3 16v3a2 2 0 0 0 2 2h3m13-5v3a2 2 0 0 1-2 2h-3M3 12h18M8 9V7h8v2m0 6v2H8v-2",
  stamp: "M6 17v-2q0-2 2-2h1q1-2 0-5a3.7 3.7 0 1 1 6 0q-1 3 0 5h1q2 0 2 2v2M4 17h16v4H4z",
  book: "M12 6Q8 3 2 4v15q6-1 10 2 4-3 10-2V4q-6-1-10 2v15",
  moon: "M20.8 14.2A9.1 9.1 0 0 1 9.8 3.1 9.2 9.2 0 1 0 20.8 14.2Z",
  sun: "M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5",
  upload: "M12 16V3m-5 5 5-5 5 5M4 14v5a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-5",
  download: "M12 3v13m-5-5 5 5 5-5M4 15v4a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-4",
  columns: "M5 4h14q2 0 2 2v12q0 2-2 2H5q-2 0-2-2V6q0-2 2-2Zm7 0v16",
  compare: "M12 2v20m-3-3H4V5h5m6 0h5v3m0 3v2m0 3v3h-5",
  shield: "M12 2Q8 5 4 5v7q.5 6 8 10 7.5-4 8-10V5q-4 0-8-3Zm-3.5 9.5 2.5 2.6 5-5",
  tick: "M5.5 12 10 16.5l9-9.5",
  down: "m6 9 6 6 6-6",
  arrow: "m9 5 7 7-7 7",
  arc: "M3 6q9 6 18 0M3 10q9 6 18 0M8 16a4 4 0 1 0 8 0",
  crop: "M6 2v14q0 2 2 2h14M2 6h14q2 0 2 2v14",
  user: "M16 7a4 4 0 1 1-8 0 4 4 0 1 1 8 0M4 21q0-7 8-7t8 7",
  picture:
    "M5 3h14q2 0 2 2v14q0 2-2 2H5q-2 0-2-2V5q0-2 2-2Zm-2 14 5-5 4 4 4-5 5 5M16 8a1.4 1.4 0 1 1-2.8 0 1.4 1.4 0 1 1 2.8 0",
  frame: "M4 8V4h4m8 0h4v4m0 8v4h-4m-8 0H4v-4m3-9h10v10H7z",
  mobile: "M8 2h8a2 2 0 0 1 2 2v16a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2ZM11 19h2",
  pen: "M4 16 16 4q2-2 4 0t0 4L8 20l-5 1 1-5ZM14 6l4 4",
  plus: "M5 12h14M12 5v14",
  minus: "M5 12h14",
  x: "M6 6l12 12M6 18 18 6",
  expand: "M9 4H4v5M15 4h5v5M9 20H4v-5m11 5h5v-5",
  shrink: "M4 9h5V4M20 9h-5V4M4 15h5v5m11-5h-5v5",
  file: "M13 2H6q-2 0-2 2v16q0 2 2 2h12q2 0 2-2V9l-7-7Zm0 0v7h7M8 13h8m-8 4h5",
  size: "M3 7 7 3h10l4 4v12q0 2-2 2H5q-2 0-2-2V7Zm0 1h18M7 15h.1M11 15h.1",
  target: "M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M12 2v5m0 10v5M2 12h5m10 0h5m-10 0h.1",
  layers: "m12 3 10 5-10 5L2 8l10-5ZM2 12l10 5 10-5M2 16l10 5 10-5",
  ok: "M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0ZM7.7 12l2.9 2.9 5.9-6",
  alert: "M12 7v6m0 3.5v.1",
  warning: "M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0ZM12 7v6m0 3.5v.1",
  info: "M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0ZM12 7.5v.1m0 3.4v5",
  reset: "M4 10a8 8 0 1 1 1 6M4 4v6h6",
};

function icon(name) {
  return (
    '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="' +
    icons[name] +
    '"/></svg>'
  );
}
all("[data-icon]").forEach((el) => el.insertAdjacentHTML("afterbegin", icon(el.dataset.icon)));

let spec,
  safeZone,
  current,
  marked,
  requestId = 0,
  markId = 0;
let mode = "qc",
  view = "dual",
  markTimer,
  toastTimer;
let loading = false;
const saving = new Set();
const examples = { "koi.jpg": "双鲤迎福.jpg", "koi-wide.jpg": "双鲤迎福 · 满幅.jpg" };
const pct = (value) => Number((value * 100).toFixed(1)) + "%";
const span = (a, b) => pct(a) + " – " + pct(b);
const kb = (n) => Number((n / 1000).toFixed(1)) + " KB";
const byZone = (id) => spec.zones.find((z) => z.id === id);
const prop = (key, value) => document.documentElement.style.setProperty("--" + key, value);

function notify(message) {
  clearTimeout(toastTimer);
  $("toast").textContent = message;
  $("toast").hidden = false;
  toastTimer = setTimeout(() => ($("toast").hidden = true), 3800);
}
function explain(error) {
  return error instanceof TypeError ? engine.failure : error.message;
}

function setup(data) {
  spec = data;
  const { canvas: c, preview: p, horizontal: h, analysis: a } = spec;
  const { safe_left: left, safe_right: right } = h;
  safeZone = byZone("safe");
  prop("ratio", c.width + " / " + c.height);
  prop("card-ratio", c.width + " / " + p.card_height);
  prop("coin-top", pct(p.button_y));
  prop("coin-size", pct(p.button_diameter));
  prop("nick", pct(p.nickname_y));
  prop("wish", pct(p.greeting_y));
  prop("lid-color", p.lid_color);
  const bands = { crop: "crop_top", avatar: "ui_occlusion", lid: "open_arc" };
  for (const [key, name] of Object.entries(bands)) {
    const zone = byZone(name);
    Object.assign($(key).style, { top: pct(zone.y0), height: pct(zone.y1 - zone.y0) });
    $(key).dataset.zone = name;
  }
  for (const [name, x, w] of [
    ["safe", left, right - left],
    ["margin-left", 0, left],
    ["margin-right", right, 1 - right],
  ]) {
    Object.assign($(name).style, {
      left: pct(x),
      width: pct(w),
      top: pct(safeZone.y0),
      height: pct(safeZone.y1 - safeZone.y0),
    });
  }
  for (const point of [0, byZone("crop_top").y1, safeZone.y0, safeZone.y1, byZone("open_arc").y0, 1]) {
    const label = document.createElement("span");
    label.textContent = label.style.top = pct(point);
    if ([safeZone.y0, safeZone.y1].includes(point)) label.className = "green";
    $("ruler").append(label);
  }
  $("ideal").style.left = pct(a.centroid_lo);
  $("ideal").style.width = pct(a.centroid_hi - a.centroid_lo);
  $("reference").style.left = $("anchor").style.left = pct(spec.anchor_y);
  $("reference").textContent = "参考位置 " + pct(spec.anchor_y);
  $("version").textContent =
    "Hongbao Cover  v" + spec.app_version + "　·　" + engine.label + "　·　安全区规则 " + spec.version;
  $("rules").innerHTML =
    `<h2>成品文件</h2><p>${c.width} × ${c.height} px · JPEG · 不超过 ${kb(c.max_bytes)}。其他比例会居中裁切。支持导入 JPEG、PNG、WebP 和 BMP，单张最大 ${spec.max_input_bytes / 1e6} MB。</p>
    <h2>主体与文字</h2><p>横向放在 ${span(left, right)}，纵向放在 ${span(safeZone.y0, safeZone.y1)}，视觉重心建议在 ${pct(spec.anchor_y)} 附近。纵向检测容差为 ${pct(a.safe_y_tolerance)}。</p>
    <h2>避开遮挡</h2><p>${spec.zones
      .filter((z) => z.forbidden)
      .map((z) => span(z.y0, z.y1) + "　" + z.name_zh)
      .join("<br>")}</p>`;
  setGreeting(spec.default_greeting);
  $("wm-text").defaultValue = spec.watermark_text;
}

// Built-in examples and user artwork follow the same inspection path.
function row(parent, symbol, label, value, ok, detail) {
  const d = document.createElement("details");
  d.innerHTML = `<summary><div class="row"><i>${icon(symbol)}</i>${label}<strong></strong>
    <i class="state${ok ? "" : " bad"}">${icon(ok ? "ok" : "warning")}</i><i class="chevron">${icon("arrow")}</i></div></summary><p></p>`;
  d.querySelector("strong").textContent = value;
  d.querySelector("p").textContent = detail;
  d.querySelector(".state").setAttribute("aria-label", ok ? "通过" : "需处理");
  d.addEventListener("toggle", () => {
    if (d.open && symbol === "scan" && $("show-box").disabled === false) {
      $("show-box").checked = true;
      layers();
    }
  });
  $(parent).append(d);
}
function advice(box, issues, concise = false) {
  if (!box) return "未识别到明显主体。可能是纯底纹或纤细文字，请结合模拟预览人工复核。";
  const { safe_left: left, safe_right: right } = spec.horizontal;
  const { width: w, height: h } = spec.canvas;
  const tips = [];
  function axis(a, b, min, max, pixels, directions) {
    if (b - a > max - min)
      tips.push("将主体" + directions[0] + "度缩小至 " + Math.floor(pixels * (max - min)) + " px 以内");
    else if (a < min || b > max)
      tips.push(
        "向" +
          directions[a < min ? 1 : 2] +
          "移动约 " +
          Math.ceil(pixels * Math.max(min - a, b - max)) +
          " px",
      );
  }
  if (issues.some((i) => i.code === "subject_outside_x")) axis(box.x0, box.x1, left, right, w, "宽右左");
  if (issues.some((i) => i.code === "subject_outside_y"))
    axis(box.y0, box.y1, safeZone.y0, safeZone.y1, h, "高下上");
  const tip = tips.length ? "按成品尺寸，建议" + tips.join("，") + "。" : "已满足安全区边距要求。";
  return concise ? tip : "主体横向 " + span(box.x0, box.x1) + "，纵向 " + span(box.y0, box.y1) + "。" + tip;
}
function renderReport(r) {
  const { hard, composition: comp } = r;
  const { issues, subject: box } = comp;
  const fail = (key) => hard.problems.includes(key);
  const intrusion = issues.filter((i) => i.code === "forbidden_intrusion");
  const placement = issues.filter((i) => i.code.startsWith("subject_outside"));
  const count = hard.problems.length + Number(!box || placement.length > 0) + Number(intrusion.length > 0);
  const c = spec.canvas;
  const review = !box && r.passed;
  const warn = count > 0;
  const verdict = document.querySelector(".verdict");
  verdict.classList.toggle("caution", warn);
  verdict.querySelector(".seal").innerHTML = icon(warn ? "alert" : "tick");
  $("verdict").textContent = review
    ? "建议人工复核"
    : warn
      ? r.passed && box
        ? "需要转换规格"
        : "构图需要调整"
      : "校验通过";
  $("summary").textContent = warn ? "共 5 项检查，" + count + " 项需要关注" : "5 项检查全部通过";
  $("specs").replaceChildren();
  row(
    "specs",
    "frame",
    "图片尺寸",
    hard.width + " × " + hard.height + " px",
    !fail("size"),
    "目标尺寸为 " + c.width + " × " + c.height + " px。导出封面时自动缩放并居中裁切，请留意边缘内容。",
  );
  row(
    "specs",
    "picture",
    "文件格式",
    hard.format,
    !fail("format"),
    "成品使用 JPEG 格式。导出时统一转为 RGB，不保留透明通道。",
  );
  row(
    "specs",
    "size",
    "文件大小",
    kb(hard.bytes),
    !fail("bytes"),
    hard.bytes.toLocaleString("zh-CN") +
      " 字节，上限为 " +
      c.max_bytes.toLocaleString("zh-CN") +
      " 字节。导出时会重新编码并控制体积。",
  );
  $("checks").replaceChildren();
  row(
    "checks",
    "scan",
    "主体位置",
    !box ? "未识别" : placement.length ? "超出边界" : "安全区内",
    !!box && !placement.length,
    advice(box, issues),
  );
  row(
    "checks",
    "layers",
    "界面遮挡",
    intrusion.length ? "存在风险" : "未发现遮挡",
    !intrusion.length,
    (intrusion.length
      ? "请避开" + intrusion.map((i) => byZone(i.zone_id).name_zh).join("、") + "。"
      : "禁区粗对比均低于阈值 " + spec.analysis.zone_focal_threshold + "。") +
      comp.zones
        .filter((z) => z.forbidden)
        .map((z) => byZone(z.id).name_zh + " " + Number(z.coarse_max.toFixed(1)))
        .join("，") +
      "。",
  );
  const off = comp.hints.some((i) => i.code === "centroid_off");
  $("pos").textContent = box ? pct(comp.centroid) : "未识别";
  $("dot").hidden = !box;
  prop("centroid", pct(comp.centroid));
  if (box) $("crosshair").dataset.value = pct(comp.centroid);
  else delete $("crosshair").dataset.value;
  $("dot").style.left = pct(comp.centroid);
  $("dot").classList.toggle("off", off);
  const hints = [];
  if (!box) hints.push("没有检测到明显主体，请人工核对文字和图案。");
  if (placement.length) hints.push(advice(box, issues, true));
  if (intrusion.length)
    hints.push("请检查" + intrusion.map((i) => byZone(i.zone_id).name_zh).join("、") + "区域。");
  if (off && box)
    hints.push("重心偏" + (comp.centroid > spec.anchor_y ? "低" : "高") + "，建议向参考位置靠拢。");
  if (comp.hints.some((i) => i.code === "aspect")) hints.push("预览已按成品比例居中裁切，请复核画面边缘。");
  if (!r.upload_ready) hints.push("导出封面将自动转换文件规格。");
  $("note").textContent = hints.join(" ");
  $("note").hidden = !hints.length;
  $("info").textContent = hard.width + " × " + hard.height + " · " + kb(hard.bytes);
  $("show-box").disabled = !box;
  $("show-box").checked = placement.length > 0;
  if (box)
    Object.assign($("subject").style, {
      top: pct(box.y0),
      left: pct(box.x0),
      width: pct(box.x1 - box.x0),
      height: pct(box.y1 - box.y0),
    });
  $("margin-left").classList.toggle("bad", !!box && box.x0 < spec.horizontal.safe_left);
  $("margin-right").classList.toggle("bad", !!box && box.x1 > spec.horizontal.safe_right);
  all(".shade").forEach((el) =>
    el.classList.toggle(
      "bad",
      intrusion.some((i) => el.dataset.zone === i.zone_id),
    ),
  );
  layers();
}

function layers() {
  $("subject").hidden = !$("show-box").checked || $("show-box").disabled;
  $("drop").classList.toggle("no-safe", !$("show-safe").checked);
  $("drop").classList.toggle("no-mask", !$("show-mask").checked);
}
all("#layers input").forEach((box) => (box.onchange = layers));
function menu(open) {
  $("files").hidden = !open;
  $("choose").setAttribute("aria-expanded", String(open));
}
$("choose").onclick = () => menu($("files").hidden);
document.addEventListener("click", (e) => {
  if (!e.target.closest(".file-wrap")) menu(false);
});
all(".import").forEach(
  (el) =>
    (el.onclick = () => {
      menu(false);
      $("file").click();
    }),
);
$("file").onchange = (e) => {
  if (e.target.files.length) load(e.target.files[0]);
  e.target.value = "";
};
all("[data-example]").forEach((el) => (el.onclick = () => load(null, el.dataset.example)));
function lock(on) {
  loading = on;
  $("busy").hidden = !on;
  for (const id of ["json", "proof", "export", "mode-wm"])
    $(id).disabled = on || !current || saving.has(id);
  $("save").disabled = on || !marked;
}
async function load(input, example) {
  menu(false);
  if (!spec) return;
  $("toast").hidden = true;
  const id = ++requestId;
  lock(true);
  try {
    const file =
      input || new File([await engine.example(example)], examples[example], { type: "image/jpeg" });
    if (!file.size || file.size > spec.max_input_bytes)
      throw Error("请选择非空图片，大小不超过 " + spec.max_input_bytes / 1e6 + " MB。");
    const report = await engine.check(file);
    if (!["JPEG", "PNG", "WEBP", "BMP"].includes(report.hard.format))
      throw Error("请选择 JPEG、PNG、WebP 或 BMP 图片。");
    if (id !== requestId) return;
    const url = URL.createObjectURL(file);
    const img = new Image();
    img.src = url;
    try {
      await img.decode();
    } catch {
      URL.revokeObjectURL(url);
      throw Error("浏览器无法显示这张图片。");
    }
    if (id !== requestId) {
      URL.revokeObjectURL(url);
      return;
    }
    if (current) URL.revokeObjectURL(current.url);
    ++markId;
    clearTimeout(markTimer);
    if (marked) URL.revokeObjectURL(marked.url);
    marked = null;
    $("result").removeAttribute("src");
    current = { file, url, report, stem: file.name.replace(/\.[^.]+$/, "") };
    for (const name of ["source", "phone-art", "detail-art", "raw", "thumb"]) $(name).src = url;
    $("demo").hidden = !example;
    $("filename").textContent = file.name;
    $("filename").title = file.name;
    $("show-mask").checked = $("show-safe").checked = true;
    renderReport(report);
    setOpened(false);
    setMode(mode);
  } catch (error) {
    if (id === requestId) notify(explain(error));
  } finally {
    if (id === requestId) lock(false);
  }
}
document.addEventListener("dragover", (e) => {
  if (!e.dataTransfer.types.includes("Files")) return;
  e.preventDefault();
  $("drag").hidden = false;
});
document.addEventListener("dragleave", (e) => {
  if (!e.relatedTarget) $("drag").hidden = true;
});
document.addEventListener("drop", (e) => {
  e.preventDefault();
  $("drag").hidden = true;
  if (e.dataTransfer.files.length) load(e.dataTransfer.files[0]);
});
document.addEventListener("paste", (e) => {
  if (e.target.matches?.("input[type=text]") || document.querySelector("dialog[open]")) return;
  const image = [...e.clipboardData.files].find((f) => f.type.startsWith("image/"));
  if (image) load(image);
});

function setOpened(open) {
  document.querySelector(".opened").hidden = !open;
  document.querySelector(".packet").hidden = open;
  $("replay").innerHTML = (open ? "返回红包" : "查看详情") + icon("arrow");
  $("replay").title = open ? "返回红包" : "预览红包详情页";
  $("replay").setAttribute("aria-label", $("replay").title);
  $("coin").disabled = open;
  $("greeting-edit").querySelector("span").textContent = open ? "详情页预览" : "拆红包预览";
}
function setGreeting(text) {
  $("greeting").value = text;
  all(".wish").forEach((el) => (el.textContent = text));
  prop("gsize", Math.min(6.25, 78 / [...text].length) + "cqw");
}
$("replay").onclick = () => setOpened(document.querySelector(".opened").hidden);
$("coin").onclick = () => setOpened(true);
$("greeting-edit").onclick = () => {
  $("greeting").value = document.querySelector(".wish").textContent;
  $("greet").showModal();
  $("greeting").select();
};
$("greet-form").onsubmit = (e) => {
  e.preventDefault();
  setGreeting($("greeting").value.trim() || spec.default_greeting);
  $("greet").close();
};
$("guide").onclick = () => $("help").showModal();
all("dialog .close").forEach((btn) => (btn.onclick = () => btn.closest("dialog").close()));
all("dialog").forEach((d) =>
  d.addEventListener("click", (e) => {
    const r = d.getBoundingClientRect();
    if (
      e.target === d &&
      (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom)
    )
      d.close();
  }),
);
function theme(dark) {
  document.documentElement.dataset.theme = dark ? "dark" : "light";
  $("theme").innerHTML = icon(dark ? "sun" : "moon");
  $("theme").title = dark ? "切换浅色模式" : "切换深色模式";
  $("theme").setAttribute("aria-label", $("theme").title);
}
try {
  theme(localStorage.getItem("hongbao.theme") === "dark");
} catch {
  theme(false);
}
$("theme").onclick = () => {
  theme(document.documentElement.dataset.theme !== "dark");
  try {
    localStorage.setItem("hongbao.theme", document.documentElement.dataset.theme);
  } catch {}
};

let zoom = 1,
  dx = 0,
  dy = 0,
  pan;
function magnify(next, x = 0, y = 0) {
  const factor = Math.min(3, Math.max(0.6, Math.round(next * 100) / 100));
  const dxMax = Math.max(0, ((factor - 1) * $("drop").clientWidth) / 2);
  const dyMax = Math.max(0, ((factor - 1) * $("drop").clientHeight) / 2);
  dx = Math.max(-dxMax, Math.min(dxMax, x + ((dx - x) * factor) / zoom));
  dy = Math.max(-dyMax, Math.min(dyMax, y + ((dy - y) * factor) / zoom));
  zoom = factor;
  prop("mag", zoom);
  prop("dx", dx + "px");
  prop("dy", dy + "px");
  $("scale").textContent = pct(zoom);
  $("more").disabled = zoom >= 3;
  $("less").disabled = zoom <= 0.6;
  $("drop").classList.toggle("zoomed", zoom > 1);
}
$("more").onclick = () => magnify(zoom + 0.2);
$("less").onclick = () => magnify(zoom - 0.2);
$("scale").onclick = () => magnify(1);
$("drop").addEventListener(
  "wheel",
  (e) => {
    if (
      e.ctrlKey ||
      $("drop").clientWidth < 600 ||
      (document.documentElement.scrollHeight > innerHeight + 2 &&
        !e.shiftKey &&
        !$("workspace").classList.contains("full"))
    )
      return;
    e.preventDefault();
    const r = $("drop").getBoundingClientRect();
    magnify(
      zoom - Math.sign(e.deltaY) * 0.1,
      e.clientX - r.left - r.width / 2,
      e.clientY - r.top - r.height / 2,
    );
  },
  { passive: false },
);
$("drop").onpointerdown = (e) => {
  if (zoom <= 1 || e.target.closest("button")) return;
  pan = { x: e.clientX - dx, y: e.clientY - dy };
  $("drop").setPointerCapture(e.pointerId);
  $("drop").classList.add("panning");
};
$("drop").onpointermove = (e) => {
  if (!pan) return;
  dx = e.clientX - pan.x;
  dy = e.clientY - pan.y;
  magnify(zoom);
};
$("drop").onlostpointercapture = () => {
  pan = null;
  $("drop").classList.remove("panning");
};
$("expand").onclick = () => {
  const full = $("workspace").classList.toggle("full");
  $("expand").innerHTML = icon(full ? "shrink" : "expand");
  $("expand").title = full ? "退出全屏 (Esc)" : "全屏预览";
  $("expand").setAttribute("aria-label", $("expand").title);
  magnify(1);
};
document.onkeydown = (e) => {
  if (e.key !== "Escape" || document.querySelector("dialog[open]")) return;
  if (!$("files").hidden) menu(false);
  else if ($("workspace").classList.contains("full")) $("expand").click();
};
function showView() {
  const which = mode === "qc" ? view : "wm";
  $("drop").dataset.view = which;
  all("#views button").forEach((btn) =>
    btn.setAttribute("aria-pressed", String(btn.dataset.view === view)),
  );
  $("layers").hidden = which !== "dual" && which !== "zone";
  $("info").hidden = !$("layers").hidden;
  magnify(1);
}
all("#views button").forEach(
  (btn) =>
    (btn.onclick = () => {
      view = btn.dataset.view;
      showView();
    }),
);
function setMode(next) {
  mode = next;
  const qc = mode === "qc";
  $("mode-qc").setAttribute("aria-pressed", String(qc));
  $("mode-wm").setAttribute("aria-pressed", String(!qc));
  $("wm").hidden = $("compare").hidden = qc;
  $("views").hidden = $("report").hidden = !qc;
  showView();
  if (!qc && current) updateMark();
}
$("mode-qc").onclick = () => setMode("qc");
$("mode-wm").onclick = () => setMode("wm");

// Ignore late responses when the user changes the source or watermark options.
function updateMark() {
  const id = ++markId,
    file = current.file;
  const text = $("wm-text").value.trim(),
    form = new FormData($("wm-form"));
  clearTimeout(markTimer);
  $("save").disabled = true;
  if (marked) URL.revokeObjectURL(marked.url);
  marked = null;
  $("result").src = current.url;
  $("wm-status").textContent = text ? "正在生成水印…" : "请输入水印文字";
  if (!text) return;
  markTimer = setTimeout(async () => {
    try {
      const blob = await engine.watermark(file, {
        text,
        style: form.get("style"),
        level: form.get("level"),
      });
      if (id !== markId || file !== current.file) return;
      marked = { url: URL.createObjectURL(blob), blob };
      $("result").src = marked.url;
      $("save").disabled = loading;
      $("wm-status").textContent = "JPEG · " + kb(blob.size) + " · 已生成";
    } catch (error) {
      if (id === markId) $("wm-status").textContent = explain(error);
    }
  }, 260);
}
$("wm-form").oninput = updateMark;
$("reset").onclick = () => {
  $("wm-form").reset();
  updateMark();
};
$("hold").onpointerdown = (e) => {
  $("hold").setPointerCapture(e.pointerId);
  $("drop").dataset.view = "raw";
};
$("hold").onlostpointercapture = () => {
  $("drop").dataset.view = "wm";
};
$("hold").onkeydown = (e) => {
  if (e.key === " ") $("drop").dataset.view = "raw";
};
$("hold").onkeyup = $("hold").onblur = () => {
  if (mode === "wm") $("drop").dataset.view = "wm";
};
$("wm-form").onsubmit = (e) => {
  e.preventDefault();
  if (marked) download(marked.blob, current.stem + "_水印.jpg");
};

function download(blob, name) {
  const link = document.createElement("a");
  link.download = name;
  link.href = URL.createObjectURL(blob);
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 30000);
}
$("json").onclick = () =>
  download(
    new Blob(
      [JSON.stringify({ spec_version: spec.version, engine: engine.label, ...current.report }, null, 2)],
      {
        type: "application/json",
      },
    ),
    current.stem + "_报告.json",
  );
async function saveImage(type) {
  const item = current,
    btn = $(type);
  const old = btn.innerHTML;
  saving.add(type);
  btn.disabled = true;
  btn.textContent = "处理中…";
  try {
    if (type === "proof") {
      const greeting = document.querySelector(".wish").textContent;
      const blob = await engine.proof(item.file, greeting);
      if (item === current) download(blob, item.stem + "_质检.jpg");
      return;
    }
    const jpeg = await engine.exportCover(item.file);
    const result = await engine.check(jpeg);
    if (item !== current) return;
    if (!result.upload_ready) throw Error("成品规格复查未通过，请检查原图。");
    if (!result.passed || !result.composition.subject) {
      $("warning").textContent =
        (result.passed
          ? "未识别到明确主体，请人工核对画面。"
          : "导出后的 JPEG 仍存在构图风险，请检查主体边界与遮挡区域。") + "文件规格已满足要求。";
      $("anyway").onclick = () => {
        $("confirm").close();
        download(jpeg, item.stem + "_封面.jpg");
      };
      $("confirm").showModal();
    } else {
      download(jpeg, item.stem + "_封面.jpg");
      notify("成品复检通过 · JPEG · " + kb(jpeg.size));
    }
  } catch (error) {
    notify(explain(error));
  } finally {
    saving.delete(type);
    btn.disabled = loading;
    btn.innerHTML = old;
  }
}
$("proof").onclick = () => saveImage("proof");
$("export").onclick = () => saveImage("export");

async function start() {
  lock(true);
  try {
    setup(await engine.rules());
    await load(null, "koi.jpg");
  } catch (error) {
    $("busy").hidden = true;
    $("verdict").textContent = "无法启动";
    $("summary").textContent = engine.failure;
    document.querySelector(".verdict").classList.add("caution");
    document.querySelector(".seal").innerHTML = icon("alert");
    notify(explain(error));
  }
}
start();
