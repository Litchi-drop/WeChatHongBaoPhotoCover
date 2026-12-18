"use strict";

// Same two 8-bit passes as Pillow BoxBlur. Extend the edge pixel at the borders.
function boxBlur(gray, width, height, radius) {
  const horizontal = new Uint8Array(gray.length);
  const output = new Uint8Array(gray.length);

  function pass(src, dst, length, lines, step, pitch) {
    for (let line = 0; line < lines; line++) {
      const start = line * pitch;
      let sum = (radius + 1) * src[start];
      for (let i = 1; i <= radius; i++) sum += src[start + i * step];
      for (let i = 0; i < length; i++) {
        dst[start + i * step] = Math.round(sum / (2 * radius + 1));
        sum += src[start + Math.min(length - 1, i + radius + 1) * step];
        sum -= src[start + Math.max(0, i - radius) * step];
      }
    }
  }
  pass(gray, horizontal, width, height, 1, width);
  pass(horizontal, output, height, width, width, 1);
  return output;
}

// Linear interpolation between order statistics reproduces numpy.percentile.
// A reused 256-bin histogram avoids sorting every row, column and grid cell.
function contrastSampler(gray, width) {
  const bins = new Uint32Array(256);
  function quantile(index) {
    let rank = Math.floor(index);
    let v = 0;
    while (rank >= bins[v]) rank -= bins[v++];
    if (rank + 1 < bins[v] || index === Math.floor(index)) return v;
    let next = v + 1;
    while (!bins[next]) next++;
    return v + (next - v) * (index - Math.floor(index));
  }
  return (left, top, right, bottom) => {
    if (right <= left || bottom <= top) return 0;
    bins.fill(0);
    for (let y = top; y < bottom; y++) {
      const end = y * width + right;
      for (let i = y * width + left; i < end; i++) bins[gray[i]]++;
    }
    const last = (right - left) * (bottom - top) - 1;
    return quantile(last * 0.9) - quantile(last * 0.1);
  };
}

// Positive, clamped 3x3 Laplacian. Texture is reported but does not fail a cover.
function fineMean(gray, w, left, top, right, bottom) {
  if (right <= left || bottom <= top) return 0;
  let sum = 0;
  for (let y = top; y < bottom; y++) {
    for (let x = left; x < right; x++) {
      const i = y * w + x;
      if (x === 0 || x === w - 1 || y === 0 || i >= gray.length - w) {
        sum += gray[i];
        continue;
      }
      const edge =
        8 * gray[i] -
        gray[i - 1] -
        gray[i + 1] -
        gray[i - w - 1] -
        gray[i - w] -
        gray[i - w + 1] -
        gray[i + w - 1] -
        gray[i + w] -
        gray[i + w + 1];
      sum += Math.min(255, Math.max(0, edge));
    }
  }
  return sum / ((right - left) * (bottom - top));
}

function locateSubject(contrast, rules) {
  const { width, height } = rules.canvas;
  const { rows, cols, blur_radius: bias, focal_cell_threshold: threshold } = rules.analysis;
  const cw = Math.floor(width / cols),
    ch = Math.floor(height / rows);
  let left = width,
    right = 0,
    top = height,
    bottom = 0;
  let total = 0,
    moment = 0;
  for (let row = 0; row < rows; row++) {
    for (let col = 0; col < cols; col++) {
      const x = col * cw,
        y = row * ch;
      const value = contrast(x, y, x + cw, y + ch);
      total += value;
      moment += (value * (row + 0.5)) / rows;
      if (value < threshold) continue;
      left = Math.min(left, x);
      top = Math.min(top, y);
      right = Math.max(right, x + cw);
      bottom = Math.max(bottom, y + ch);
    }
  }
  const centroid = total ? moment / total : 0.5;
  if (!right) return { centroid, subject: null };

  // Refine all sides to single pixels before compensating for the blur halo.
  for (let y = top; y < bottom; y++) {
    if (contrast(left, y, right, y + 1) >= threshold) {
      top = y;
      break;
    }
  }
  for (let y = bottom - 1; y >= top; y--) {
    if (contrast(left, y, right, y + 1) >= threshold) {
      bottom = y + 1;
      break;
    }
  }
  for (let x = left; x < right; x++) {
    if (contrast(x, top, x + 1, bottom) >= threshold) {
      left = x;
      break;
    }
  }
  for (let x = right - 1; x >= left; x--) {
    if (contrast(x, top, x + 1, bottom) >= threshold) {
      right = x + 1;
      break;
    }
  }
  left = Math.min(width, left + bias);
  top = Math.min(height, top + bias);
  right = Math.max(left, right - bias);
  bottom = Math.max(top, bottom - bias);
  return {
    centroid,
    subject: {
      top,
      bottom,
      left,
      right,
      y0: top / height,
      y1: bottom / height,
      x0: left / width,
      x1: right / width,
    },
  };
}

function analyzePixels(rgba, sourceWidth, sourceHeight, rules) {
  const { canvas, analysis: a, horizontal: h } = rules;
  const { width: w, height: ht } = canvas;
  const gray = new Uint8Array(w * ht);
  for (let i = 0, j = 0; i < gray.length; i++, j += 4) {
    gray[i] = (19595 * rgba[j] + 38470 * rgba[j + 1] + 7471 * rgba[j + 2] + 32768) >> 16;
  }
  const contrast = contrastSampler(boxBlur(gray, w, ht, a.blur_radius), w);
  const { subject, centroid } = locateSubject(contrast, rules);
  const issues = [],
    hints = [];
  const left = Math.floor(w * h.safe_left),
    right = Math.floor(w * h.safe_right);
  const zones = rules.zones.map(({ id, forbidden, y0, y1 }) => {
    const top = Math.floor(ht * y0),
      bottom = Math.floor(ht * y1);
    const x = (i) => left + Math.floor(((right - left) * i) / a.subgrid_cols);
    const y = (i) => top + Math.floor(((bottom - top) * i) / a.subgrid_rows);
    let coarse_max = 0,
      fine = 0;
    for (let r = 0; r < a.subgrid_rows; r++) {
      for (let c = 0; c < a.subgrid_cols; c++) {
        coarse_max = Math.max(coarse_max, contrast(x(c), y(r), x(c + 1), y(r + 1)));
        fine += fineMean(gray, w, x(c), y(r), x(c + 1), y(r + 1));
      }
    }
    if (forbidden && coarse_max >= a.zone_focal_threshold) {
      issues.push({
        code: "forbidden_intrusion",
        zone_id: id,
        value: coarse_max,
        limit: a.zone_focal_threshold,
      });
    }
    return { id, forbidden, y0, y1, coarse_max, fine_mean: fine / (a.subgrid_rows * a.subgrid_cols) };
  });
  if (subject) {
    const safe = rules.zones.find((z) => z.id === "safe");
    if (subject.y0 < safe.y0 - a.safe_y_tolerance || subject.y1 > safe.y1 + a.safe_y_tolerance)
      issues.push({ code: "subject_outside_y", zone_id: "", value: subject.y0, limit: subject.y1 });
    if (subject.x0 < h.safe_left || subject.x1 > h.safe_right)
      issues.push({ code: "subject_outside_x", zone_id: "", value: subject.x0, limit: subject.x1 });
  } else hints.push({ code: "no_subject", value: 0 });
  if (centroid < a.centroid_lo || centroid > a.centroid_hi)
    hints.push({ code: "centroid_off", value: centroid });
  const ratio_deviation = Math.abs(sourceWidth / sourceHeight / (w / ht) - 1);
  if (ratio_deviation > a.aspect_tolerance) hints.push({ code: "aspect", value: ratio_deviation });
  return {
    source_width: sourceWidth,
    source_height: sourceHeight,
    ratio_deviation,
    centroid,
    subject,
    issues,
    hints,
    zones,
  };
}
