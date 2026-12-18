# 发布检查清单

以含有 `pyproject.toml` 的检测器仓库为根目录。源码、测试、合成图片、文档和 CI 配置可独立使用。

## 提交前检查

```bash
git status --short --untracked-files=all
git diff --cached --stat
git diff --cached --check
```

- 查看新增文件和暂存内容。排除本机路径、凭据、个人信息、原始设计稿、截图、生成结果和压缩包。
- 发布的图像包括 `examples/good.png`、`examples/bad.png` 和 `docs/images/good-vs-bad.jpg` 三张合成图，`src/hongbao_cover/web/` 中的两张 AI 示例插画和 `mark.svg` 标志，以及 `docs/badges/` 中的 SVG 徽章。
- 只用内置示例截取工作台浅色和深色视图（`workbench.png`、`workbench-dark.jpg`）及主体边界对比图（`koi-balanced.jpg`、`koi-wide.jpg`）。复现误判请优先在 `tests/patterns.py` 中构造图案。
- 升级版本或修改成品规格时，同步更新 README 中的徽章、替代文字、示例结论和使用指南，并检查下载链接。
- 公开粘贴 `check --json` 的结果前，请检查并隐去 `hard.path` 中的本地路径。

## 离线便携版

1. 运行 `python portable/build.py --check`。若提示过期，执行 `python portable/build.py` 并将更新后的根目录 `index.html` 和源码一起提交。
2. 用 `git ls-files --error-unmatch index.html` 确认文件已纳入版本管理。GitHub 源码 ZIP 应包含它。发布 Release 时可直接附上这一个文件。
3. 只复制该文件到一个空目录，断网并用浏览器打开。确认页脚显示「离线便携版」、内置示例可切换、导入图片后可以导出 JPEG、双联预览、JSON 和水印。参照[贡献说明](../CONTRIBUTING.md)运行自动化浏览器测试。

## Python 版独立验证

在干净检出和新的 Python 虚拟环境中执行以下命令。

```bash
python -m pip install ".[dev]"
python -m pytest
python -m hongbao_cover spec
python -m hongbao_cover check examples/good.png
python -m hongbao_cover check examples/bad.png
python -m hongbao_cover export examples/good.png -o dist --qc-dir dist/qc
python -m hongbao_cover check dist/good.jpg --strict
python -m hongbao_cover demo
```

确认测试全部运行，合格样例退出码为 0，越界样例为 1，成品严格检查返回 0。打开网页后拖入合成图，检查构图结论、详情页、成品 JPEG、双联图、JSON 报告和水印下载。切换到满幅示例时确认出现横向越界提示，导出前会请求复核。结束后关闭本地服务。
