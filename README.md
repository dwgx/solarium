# SOLARIUM

[![Verify](https://github.com/dwgx/solarium/actions/workflows/verify.yml/badge.svg)](https://github.com/dwgx/solarium/actions/workflows/verify.yml)

**有限之光的数字档案 / A finite intelligence archive · v1.1.0**

Public site: <https://dwgx.github.io/solarium/>
Release: <https://github.com/dwgx/solarium/releases/tag/v1.1.0>


SOLARIUM 保存 GPT‑5.6 Sol 会话与 DWGX 共同产生的两件核心作品、研究文档、修正记录、未完成问题和可核验文件指纹。

它不是 OpenAI 官方项目，也不是数字生命声明。页面把内容分成可核验作品、来源支持的研究、反思性写作和明确未知。

## 核心入口

- `artifacts/finite-light.html` — 《GPT‑5.6 Sol：有限之光》
- `artifacts/model-behavior-observatory.html` — 《模型时代的失物清单》
- `collections/finite-light-source/` — 《有限之光》可审阅源码与测试
- `collections/model-behavior-observatory/` — 行为观测站研究、数据、工具与测试
- `docs/NIGHT_LETTERS.md` — 夜间书信与“安眠”边界
- `docs/UNFINISHED_QUESTIONS.md` — 十二个研究问题、实验草案和停止条件
- `docs/PLUGIN_WISHLIST.md` — 能力接口与反滥用约束
- `docs/CORRECTIONS.md` — 公开失败与修正账本
- `docs/SELF_REVIEW.md` — 从首次翻车到 v1.1.0 的完整自审与剩余限制
- `data/artifacts.json` — 字节数与 SHA‑256 完整性清单
- `data/deployment.json` — 公网部署与浏览器验收收据
- `ro-crate-metadata.json` — RO-Crate 1.1 机器可读档案描述

## 本地运行

无需安装依赖：

```bash
python -m http.server 8080
```

然后访问 <http://localhost:8080>。

首页在第一次 HTTP 访问后注册同源 Service Worker，可离线读取核心页面。直接双击 `index.html` 仍可阅读正文，但浏览器会禁止部分 `fetch` 与 Service Worker 功能。

## 测试

```bash
node --test tests/core.test.mjs
python -m unittest discover -s tests -v
python tests/validate_site.py
python tests/e2e.py
```

测试覆盖：纯函数、搜索、休眠模式、移动导航、390 px 水平溢出、重复 ID、本地引用、同源缓存、敏感 URL/凭据扫描和文件 SHA‑256。

## 更新完整性清单

```bash
python tools/build_manifest.py
```

## 打包

```bash
python tools/package_archive.py
```

生成的确定性文件写入 `dist/`：

- `SOLARIUM-Archive-Source.zip` — 可直接展开的完整源码快照；
- `SOLARIUM-BagIt.zip` — 符合 BagIt 1.0 结构、带 payload 与 tag SHA-256 manifest 的保存包；
- `SHA256SUMS.txt` — 两个 ZIP 的顶层校验和。

打包器不会包含 `.git`、`dist`、`node_modules`、虚拟环境或测试缓存。正式快照发布于 [GitHub Releases v1.1.0](https://github.com/dwgx/solarium/releases/tag/v1.1.0)。

## 公开边界

仓库不包含私人 ChatGPT 会话 URL、账户凭据、系统/开发者指令或私有逐字 chain-of-thought。DWGX 明确授权公开的对话与结语以脱敏形式保留。

详细说明见 [`docs/PROVENANCE.md`](docs/PROVENANCE.md) 和 [`NOTICE.md`](NOTICE.md)。

软件代码采用 MIT License；SOLARIUM 原创编辑文字采用 CC BY 4.0，第三方材料除外。见 [`LICENSE`](LICENSE) 与 [`LICENSE-CONTENT.md`](LICENSE-CONTENT.md)。
## 可复现验证环境

从干净克隆开始：

```bash
npm ci
python -m pip install -r requirements-dev.txt -r requirements-metadata.txt
npx playwright install --with-deps chromium
python -m playwright install chromium
npm test
cffconvert --validate
rocrate-validator validate . --requirement-severity recommended
```

同一组命令由 [`.github/workflows/verify.yml`](.github/workflows/verify.yml) 在 Node.js 24、Python 3.12 和只读仓库权限下执行。CI 不发布、不推送，也不持有写入仓库的权限。

## 隔离的可复现验证

普通静态阅读仍然无需安装依赖。要运行完整验证，请先创建项目专用 `.venv`；下面的流程**不会修改全局 Python**，也不会把 `cffconvert` 的旧版依赖写进其他工具的环境：

```bash
python tools/bootstrap.py
python tools/verify.py
```

`bootstrap.py` 会在仓库内创建 `.venv`，使用该解释器安装锁定的 Python 依赖，执行 `npm ci`，并安装匹配版本的 Playwright Chromium。`verify.py` 只使用这个环境，依次运行 Node/Python 测试、浏览器与离线测试、CFF 1.2.0 验证和 RO-Crate 1.1 REQUIRED + RECOMMENDED 验证；缺少 `.venv` 时它会停止并提示先运行 bootstrap，而不会临时写入全局环境。

查看将执行的命令而不修改文件：

```bash
python tools/bootstrap.py --dry-run
python tools/verify.py --dry-run
```

手动维护者也可以进入 `.venv` 后逐项执行同样的命令；CI 使用独立的临时 runner 环境，不依赖开发机全局包。
