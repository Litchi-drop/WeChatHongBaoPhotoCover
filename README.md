<h1 align="center">
  <img src="src/hongbao_cover/web/mark.svg" width="31" alt="" />
  红包封面 Lab · Hongbao&nbsp;Cover
</h1>

<p align="center"><strong>发出去之前，先替收红包的人拆一次。</strong></p>

<p align="center">
  拖入一张微信红包封面，看看头像、祝福语和「開」按钮会挡住哪里。<br />
  预览、校验、导出，一个 HTML 文件就够了。离线可用，图片只在本机处理。
</p>

<p align="center">
  <a href="CHANGELOG.md"><img src="docs/badges/version.svg" alt="版本 v0.4.0" /></a>
  <a href="README.zh-CN.md"><img src="docs/badges/offline.svg" alt="单文件 HTML 离线运行" /></a>
  <a href="docs/spec.md"><img src="docs/badges/canvas.svg" alt="画布 957 × 1278 像素" /></a>
  <a href="src/hongbao_cover/data/cover_spec.yaml"><img src="docs/badges/jpeg.svg" alt="JPEG ≤ 500 KB" /></a>
  <a href="LICENSE"><img src="docs/badges/license.svg" alt="MIT 许可" /></a>
</p>

<p align="center">
  <a href="https://github.com/Litchi-drop/WeChatHongBaoPhotoCover/archive/refs/heads/main.zip"><strong>下载 ZIP</strong></a>
  · <a href="README.zh-CN.md">使用指南</a>
  · <a href="docs/spec.md">安全区原理</a>
  · <a href="https://github.com/Litchi-drop/WeChatHongBaoPhotoCover/issues/new?template=wrong_verdict.yml">反馈误判</a>
  · <a href="README.en.md">English</a>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/workbench-dark.jpg" />
  <img src="docs/images/workbench.png" alt="红包封面 Lab 工作台。左边在锦鲤封面上标出安全区，中间模拟拆红包，右边给出五项检测报告。" width="100%" />
</picture>

## 双击打开，试拆一个红包

1. **打开工作台**　[下载项目 ZIP](https://github.com/Litchi-drop/WeChatHongBaoPhotoCover/archive/refs/heads/main.zip) 并解压，双击根目录的 `index.html`。无需安装 Python、Node.js 或启动服务。
2. **试拆红包**　点手机上的「開」，看看进入详情页后，画面顶部被裁掉了多少。点下方的铅笔，换成你打算发的祝福语。
3. **检查自己的图**　拖入、粘贴或点击「导入封面」。展开右侧检测项查看调整建议，点「导出封面」保存自动裁切、压缩并复检过的 JPEG。

> **换电脑只需带走 [index.html](index.html)。** 也可以在 GitHub 文件页点 **Download raw file** 单独下载。请用现代浏览器打开，文件预览器可能无法运行脚本或保存图片。

## 同一对锦鲤，为什么只有一张通过？

两张内置示例都是 **957 × 1278** 的 JPEG，文件也都小于 **500,000 字节**。点左上角的文件名切换示例，再勾选「主体边界」，就能看出区别。

| 双鲤迎福 · 校验通过 | 双鲤迎福 · 满幅 · 左右越界 |
| :---: | :---: |
| ![锦鲤和浪花的蓝色边界在绿色安全框内](docs/images/koi-balanced.jpg) | ![放大后两侧浪花进入橙色斜线标记的边距](docs/images/koi-wide.jpg) |
| 主体横向约 **19% – 80%**，两侧都有余量 | 主体横向约 **6% – 93%**，左右都挤进了边距 |

绿色框是建议保留给主体的区域，蓝色框是工具估算的主体范围。按当前规则，左右各留 **12%**。修改右图时，可以保持红色底纹铺满画布，只把锦鲤和浪花缩到约 **727 像素**宽并水平居中。

## 交付前，留一份给自己核对

| 想做什么 | 在工作台里这样做 |
| --- | --- |
| 看清哪里可能被挡住 | 在「对照」中开关安全区、遮挡区和主体边界。悬停「视觉重心」定位画面的重心。 |
| 导出可提交的文件 | 点「导出封面」。工具会重新读取导出的 JPEG，检查尺寸、格式、体积和构图。仍有风险时，保存前会提醒复核。 |
| 把修改意见发给设计师 | 「保存质检图」将安全区和拆红包预览并排放在一张图里。「导出报告」保存当前输入图的 JSON 检测结果。 |
| 发带水印的选片图 | 在「水印工具」中填写文字，选择金色或白色与三档强度，按住对比按钮查看原图。 |

支持 JPEG、PNG、WebP 和 BMP，单张最大 **25 MB**。不同宽高比的图片会居中裁切，请检查边缘的落款和小字。

本项目独立开发，安全区来自实测估算。极细的文字可能漏检，大面积渐变也可能触发提示。请结合预览图目检，最终审核以微信平台为准。[了解为什么 43.4% 和 40% 会得到不同结论](docs/spec.md)

## 批量处理与开发

需要检查一整批图时，可以使用 **Python 3.10+** 命令行。浏览器版和命令行共用[同一份安全区配置](src/hongbao_cover/data/cover_spec.yaml)。

```bash
python -m pip install .
python -m hongbao_cover check examples/good.png
python -m hongbao_cover export examples/good.png -o dist --qc-dir dist/qc
python -m hongbao_cover check dist/good.jpg --strict
```

将输入路径替换为图片目录即可批量处理。默认 `check` 按构图给出结论，`--strict` 会同时检查文件规格。更多示例见[命令行指南](README.zh-CN.md#可选的-python-命令行与批处理)。

欢迎用合成图复现误判，也欢迎改进检测算法和界面。提交报告时请移除本机路径，避免上传未获授权的作品。

[源码导览](src/README.md) · [参与开发](CONTRIBUTING.md) · [自动化测试](https://github.com/Litchi-drop/WeChatHongBaoPhotoCover/actions/workflows/ci.yml) · [更新日志](CHANGELOG.md) · [开发方向](ROADMAP.md)

程序和文档采用 [MIT 许可](LICENSE)。示例锦鲤插画由 AI 为本项目生成。用户导入的图片归原权利人所有。
