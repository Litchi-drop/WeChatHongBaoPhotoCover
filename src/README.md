# 红包封面检查器源码导览

[安装及使用说明](../README.zh-CN.md) · [安全区与误判案例](../docs/spec.md)

## 程序结构

| 模块 | 职责 |
| --- | --- |
| `hongbao_cover/__main__.py`、`cli.py` | 命令入口、批量处理、退出码 |
| `hongbao_cover/demo.py` | 本机 HTTP 服务、内存导出与静态资源清单 |
| `hongbao_cover/web/` | 两版共用的工作台界面、图标和示例，`server.js` 对接可选的本机服务 |
| [portable/](../portable/) | `analysis.js` 检测像素，`engine.js` 通过 Canvas 处理图片，`build.py` 将界面、规则和资源打包成单个 HTML |
| `hongbao_cover/spec.py`、`data/cover_spec.yaml` | 读取画布、阈值、分区和预览参数 |
| `hongbao_cover/geometry.py` | 文件规格检查、主体定位和遮挡检测 |
| `hongbao_cover/present.py` | 中文、英文及 JSON 报告 |
| `hongbao_cover/export.py` | 居中裁切、缩放、限制 JPEG 体积 |
| `hongbao_cover/preview.py` | 安全区标尺和拆红包弹窗示意 |
| `hongbao_cover/watermark.py`、`fonts.py` | 平铺水印和系统字体选择 |

## 依赖

直接打开仓库根目录的 [index.html](../index.html) 只需现代浏览器。Windows 启动器打开同一个文件。

命令行、本机服务和重新生成单文件需要 Python 3.10 或更高版本。Pillow 负责图像处理，NumPy 用于像素统计，PyYAML 读取检测配置。开发时另需 pytest。

在仓库根目录使用 `python -m pip install -e ".[dev]"` 安装可编辑包及测试依赖。使用 `python portable/build.py` 重新生成单文件。修改依赖时请同步更新 [pyproject.toml](../pyproject.toml)、[运行依赖](requirements.txt)和[开发依赖](requirements-dev.txt)中的相应条目。
