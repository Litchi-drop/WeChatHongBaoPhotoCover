# 参与开发

欢迎用中文或英文提交问题和补丁。在仓库根目录的 Python 虚拟环境中运行以下命令。

```bash
python -m pip install -e ".[dev]"
python portable/build.py --check
python -m pytest
```

请编辑 [工作台源码](src/hongbao_cover/web/) 或 [浏览器检测代码](portable/)。修改界面、算法、规则或版本后，运行 `python portable/build.py`，将生成的根目录 `index.html` 一同提交。它是用户直接拷走的完整应用。

修改判定规则时，先在 `tests/patterns.py` 中构造能复现问题的合成图，再为它添加回归测试。阈值统一保存在 [cover_spec.yaml](src/hongbao_cover/data/cover_spec.yaml)。算法变更请同步核对 `geometry.py` 和 `portable/analysis.js`。

请保留 [43.4% 边界回归测试](tests/test_geometry.py)。它检查模糊造成的边缘外扩，同时验证从 40% 起笔的主体仍会被判定为侵入遮挡区。

## 断网浏览器测试

CI 会另用 Node.js 22 和 Playwright 测试单文件副本。以下命令供开发时复现，日常使用无需安装这些工具。

```bash
npm install --no-save --no-package-lock --ignore-scripts playwright-core@1.66.1
node node_modules/playwright-core/cli.js install chromium
node tests/portable.cjs
```

测试先用 Python 创建参照结果，再将单个 HTML 复制到含中文和空格的临时路径，在断网浏览器中对照检测结果，并验证真实下载和超大 JPEG 压缩。也可运行 `node tests/portable.cjs chrome` 或 `node tests/portable.cjs msedge` 调用已安装的浏览器。

提交前请核对[发布清单](docs/publishing.md)，确保图片、测试数据和日志适合公开分享。仓库根目录采用文件白名单，新增顶层文件时需要同时检查 `.gitignore`。

请遵守[行为准则](CODE_OF_CONDUCT.md)。
