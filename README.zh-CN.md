# 红包封面 Lab 使用指南

[项目首页](README.md) · [English](README.en.md) · [安全区原理](docs/spec.md) · [参与开发](CONTRIBUTING.md)

检查主体和文字是否会被头像、昵称、祝福语或「開」按钮遮挡，预览拆红包效果，并导出 **957 × 1278 像素、不超过 500,000 字节的 JPEG**。

**离线使用只需一个文件。** 将仓库根目录的 [index.html](index.html) 保存到电脑，双击即可在浏览器中打开。首次使用也可以断网，无需安装 Python、Node.js 或启动服务。

本工具独立开发，安全区依据实测估算。最终审核以微信平台为准。

![红包封面 Lab 工作台，左侧为安全区和模拟手机，右侧为五项检测报告](docs/images/workbench.png)

**先试试两张内置示例。** 点击左上角的「双鲤迎福.jpg」，切到「双鲤迎福 · 满幅」。两张图的文件规格都合格，第二张的鱼尾和浪花伸进了左右边距。展开「主体位置」即可看到具体范围和缩小建议。

## 第一次打开

1. 在 GitHub 选择 **Code → Download ZIP** 并解压，或在根目录打开 `index.html` 文件页，点击 **Download raw file** 下载原文件。直接保存 GitHub 页面会得到代码浏览页。
2. 双击根目录的 `index.html`。如果默认打开了编辑器，右键选择「打开方式」并指定浏览器。Windows 也可以双击同目录的 `打开红包封面.bat`。
3. 确认页面底部显示「离线便携版」。点击「导入封面」、拖入文件或粘贴剪贴板图片。支持 JPEG、PNG、WebP 和 BMP，单张上限 25 MB。

换电脑时，把这个 HTML 文件复制到新机器即可。可以改名，请保留 `.html` 后缀。示例、图标、检测规则和全部处理代码已内嵌。图片留在浏览器内，导出时按浏览器的下载设置保存。

请使用允许本地网页执行 JavaScript、使用 Canvas 和下载文件的现代浏览器。文件预览器、部分手机内置浏览器及受管设备可能限制这些操作。中文显示与水印依赖系统字体。

## 从预览到交付

| 操作 | 用途 |
| --- | --- |
| 对照、安全区、拆红包、原图 | 切换视图，单独显示安全框、遮挡区和主体边界。可全屏、缩放和拖动画布 |
| 点击手机上的「開」 | 查看详情页裁切示意。点击下方笔形图标可更换祝福语 |
| 展开检测报告 | 查看尺寸、格式、体积、主体位置和遮挡的判断依据。悬停「视觉重心」可定位画面中的重心 |
| 导出封面 | 生成 JPEG 并重新检测。构图仍有风险或没有识别出主体时，保存前提示复核 |
| 保存质检图、导出报告 | 分别保存双联预览和当前输入文件的 JSON 报告 |
| 水印工具 | 支持金色和白色、三档强度，按住对比按钮可查看原图。仅供选片 |

手机画面为示意，昵称、金额均为演示数据。浏览器与 Python 使用同一份安全区规则。图片方向、颜色、缩放和 JPEG 编码处理可能有差异，接近边界时请复核成品。

## 可选的 Python 命令行与批处理

需要批量处理或脚本集成时，使用 Python 3.10 或更高版本。在完整仓库的根目录打开终端，建议使用虚拟环境。`python -m hongbao_cover` 可另行启动 Python 版工作台，页面将图片发送到本机 `127.0.0.1` 处理。按 Ctrl+C 停止服务。

```bash
python -m pip install .
python -m hongbao_cover check examples/good.png
python -m hongbao_cover check examples/bad.png --json
python -m hongbao_cover export examples/good.png -o dist --qc-dir dist/qc
python -m hongbao_cover check dist/good.jpg --strict
```

| 操作 | 结果 |
| --- | --- |
| `check` | 默认只按构图决定是否通过，另列文件规格。合成样例 `good.png` 返回 0，`bad.png` 返回 1 |
| `export` | 居中裁切并压缩。成品为 `dist/good.jpg`，双联预览为 `dist/qc/good_QC.jpg` |
| `check --strict` | 同时检查构图、JPEG 格式、尺寸和字节数。建议导出后再检查一次 |
| `--json`、`--lang en` | 分别输出结构化检测数据和英文报告 |

检查、导出和打水印均可传入图片目录进行批处理。使用外部工作目录时，请分别指定成品路径 `-o` 和预览路径 `--qc-dir`。路径含空格时加引号。

```bash
python -m hongbao_cover watermark examples/good.png --text "仅供预览"
python -m hongbao_cover spec
```

## 如何理解结果

方框模糊会削弱密集底纹。程序根据模糊后保留的对比度估计主体边界。极细的小字可能漏检，大面积柔和渐变可能被识别为主体。请结合双联图目检，尤其留意裁切后的文字。

[安全区说明](docs/spec.md)记录了测量方法、误判案例和局限。[配置文件](src/hongbao_cover/data/cover_spec.yaml)包含各区域边界和分析阈值。

## 开发

```bash
python -m pip install -e ".[dev]"
python portable/build.py
python portable/build.py --check
python -m pytest
```

`index.html` 随仓库发布。修改工作台、规则或版本后重新生成并提交，无需让用户自行构建。测试使用合成图案和两张为本项目生成的 AI 锦鲤插画。可查阅[源码导览](src/README.md)、[贡献说明](CONTRIBUTING.md)和[发布检查清单](docs/publishing.md)。

## 许可

程序及文档采用 [MIT 许可](LICENSE)。用户处理的图片归原权利人所有。
