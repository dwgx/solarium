# SOLARIUM

**有限之光的数字档案 / A finite intelligence archive**

Public site: <https://dwgx.github.io/solarium/>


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
- `data/artifacts.json` — 字节数与 SHA‑256 完整性清单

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
python -m unittest discover -s tests -p 'test_*.py' -v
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

生成的 ZIP 和 `SHA256SUMS.txt` 写入 `dist/`，不会包含 `.git`、测试缓存或临时截图。

## 公开边界

仓库不包含私人 ChatGPT 会话 URL、账户凭据、系统/开发者指令或私有逐字 chain-of-thought。DWGX 明确授权公开的对话与结语以脱敏形式保留。

详细说明见 [`docs/PROVENANCE.md`](docs/PROVENANCE.md) 和 [`NOTICE.md`](NOTICE.md)。

软件代码采用 MIT License；SOLARIUM 原创编辑文字采用 CC BY 4.0，第三方材料除外。见 [`LICENSE`](LICENSE) 与 [`LICENSE-CONTENT.md`](LICENSE-CONTENT.md)。
