"use strict";

// Opening the source template directly from a checkout should use the bundled entry point.
if (location.protocol === "file:") location.replace("../../../index.html");

const engine = (() => {
  async function request(url, input) {
    const res = await fetch(url, input ? { method: "POST", body: input } : {});
    if (!res.ok) {
      const { error } = await res.json().catch(() => ({}));
      if (error?.includes("CJK")) throw Error("没有找到中文字体，请改用英文水印。");
      if (error?.includes("unreadable")) throw Error("无法读取图片，请检查文件是否损坏。");
      if (error?.includes("cannot fit")) throw Error("压缩后仍超过体积上限，请简化画面后重试。");
      throw Error("无法处理该文件，请检查格式和本地服务。");
    }
    return res;
  }
  return {
    label: "Python 本地版",
    failure: "请确认本地服务仍在运行。",
    rules: async () => (await request("/spec.json")).json(),
    example: async (name) => (await request("/" + name)).blob(),
    check: async (file) => (await request("/check", file)).json(),
    exportCover: async (file) => (await request("/export", file)).blob(),
    proof: async (file, greeting) =>
      (await request("/proof?" + new URLSearchParams({ greeting }), file)).blob(),
    watermark: async (file, options) =>
      (await request("/watermark?" + new URLSearchParams(options), file)).blob(),
  };
})();
