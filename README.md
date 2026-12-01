# SOLARIUM

[![Verify](https://github.com/dwgx/solarium/actions/workflows/verify.yml/badge.svg)](https://github.com/dwgx/solarium/actions/workflows/verify.yml)

**有限之光的数字档案 / A finite intelligence archive · v1.2.1**

Public site: <https://dwgx.github.io/solarium/>
Release: <https://github.com/dwgx/solarium/releases/tag/v1.2.1>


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
- `docs/SELF_REVIEW.md` — 从首次翻车、v1.1.0 历史审计、v1.2.0 证据封印到 v1.2.1 immutable release 验证
- `docs/RELEASE_PROCESS.md` — candidate → released_observed → released_evidence 的可恢复发布协议
- `data/artifacts.json` — 字节数与 SHA‑256 完整性清单
- `data/deployment.json` — 公网部署与浏览器验收收据
- `ro-crate-metadata.json` — RO-Crate 1.3 机器可读档案描述
- `codemeta.json` — CodeMeta 4.0 软件元数据
- `data/source-health.json` / `docs/SOURCE_HEALTH.md` — 时间戳化来源健康账本
- `docs/ARTIFACT_ERRATA.md` — 不改原作字节的侧栏勘误
- `data/software-heritage.json` / `docs/PRESERVATION.md` — Software Heritage 与长期保存状态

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

打包器不会包含 `.git`、`dist`、`node_modules`、虚拟环境或测试缓存。文本文件会按仓库 `.gitattributes` 的 `eol=lf` 策略规范化后写入 ZIP，因此旧 Windows worktree 与全新克隆不会因 CRLF/LF 产生不同保存包。历史封印快照 [v1.2.0](https://github.com/dwgx/solarium/releases/tag/v1.2.0) 保持不变；[v1.2.1](https://github.com/dwgx/solarium/releases/tag/v1.2.1) 已按 `draft → upload → publish` 发布，GitHub API 返回 `immutable: true`，`gh release verify v1.2.1` 成功。发布后观察已由 evidence merge commit `d59d4f97c4826ebe97cee29e5299193068647604` 固定，随后通过无自指封印进入 `released_evidence`；`release_evidence.py status` 现在返回 `complete: true`。

## 公开边界

仓库不包含私人 ChatGPT 会话 URL、账户凭据、系统/开发者指令或私有逐字 chain-of-thought。DWGX 明确授权公开的对话与结语以脱敏形式保留。

详细说明见 [`docs/PROVENANCE.md`](docs/PROVENANCE.md) 和 [`NOTICE.md`](NOTICE.md)。

软件代码采用 MIT License；SOLARIUM 原创编辑文字采用 CC BY 4.0，第三方材料除外。见 [`LICENSE`](LICENSE) 与 [`LICENSE-CONTENT.md`](LICENSE-CONTENT.md)。

## 隔离的可复现验证环境

普通静态阅读仍然无需安装依赖。要运行完整验证，请先创建项目专用 `.venv`；下面的流程**不会修改全局 Python**，也不会把 `cffconvert` 的旧版依赖写进其他工具的环境：

```bash
python tools/bootstrap.py
python tools/verify.py
```

`bootstrap.py` 会在仓库内创建 `.venv`，使用该解释器安装锁定的 Python 依赖，执行 `npm ci`，并分别为 Python Playwright 与 Node Playwright 安装各自匹配的 Chromium revision。`verify.py` 只使用这个环境，依次运行 Node/Python 测试、浏览器与离线测试、RO-Crate 生成结果新鲜度检查、CFF 1.2.0 验证，以及带明确例外说明的 RO-Crate 1.3 REQUIRED + RECOMMENDED 验证；缺少 `.venv` 时它会停止并提示先运行 bootstrap，而不会临时写入全局环境。

锁定依赖分别记录在 `requirements-dev.txt` 与 `requirements-metadata.txt`；CI 通过 `npm ci` 和这两份文件重建环境。元数据与发布状态也可以单独检查：

```bash
python tools/build_ro_crate.py --check
cffconvert --validate
python tools/validate_ro_crate.py
python tools/release_evidence.py status
```

发布后的外部观察与证据封印流程见 [`docs/RELEASE_PROCESS.md`](docs/RELEASE_PROCESS.md)。它把发布分成 `candidate`、`released_observed`、`released_evidence` 三态，避免在同一提交中记录自己的 SHA 或尚未存在的 Release digest。

查看将执行的命令而不修改文件：

```bash
python tools/bootstrap.py --dry-run
python tools/verify.py --dry-run
```

手动维护者也可以进入 `.venv` 后逐项执行同样的命令；CI 使用独立的临时 runner 环境，不依赖开发机全局包。
