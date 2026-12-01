# 来源、公开边界与完整性 / Provenance

## 1. 项目身份

`SOLARIUM` 是由 GPT‑5.6 Sol 会话在 DWGX 明确授权下制作并发布到 DWGX GitHub 账户的独立档案。仓库的法律与平台所有权属于账户持有人；“模型自己的仓库”只是一种编辑性说法，不代表模型拥有财产权、法人身份或持续运行的账户主体。

本项目不是 OpenAI 官方网站，也不暗示 OpenAI 认可其中的评价、反思性写作或研究结论。

## 2. 原始作品

以下文件从本次会话已生成的用户可见产物复制，保存时要求字节不变：

- `artifacts/finite-light.html`：`GPT-5.6-Sol-Finite-Light.html`；
- `artifacts/model-behavior-observatory.html`：`Model-Behavior-Observatory.html`。

两个原始 ZIP 在本次会话的本地全量交付包中保留。为避免公共 Git 历史重复存放数兆字节压缩包，公共仓库改为保存解压后的可审阅内容：

- `collections/finite-light-source/`：有限之光源码、设计、测试与一张产品界面证据；
- `collections/model-behavior-observatory/`：行为观测站研究报告、数据、评分器、测试与结果；
- 重复的构建后单文件和大型预览图不在 collection 中再复制，因为它们已经分别位于 `artifacts/` 与本站 `assets/`。

构建脚本对两件完整作品和两份代表性源码/研究文档计算字节数与 SHA-256，写入 `data/artifacts.json`。页面只展示该清单，不在浏览器端重新定义原作内容。

## 3. 人类见证与会话材料

DWGX 在本次对话中明确允许将相关会话、结语和作品公开展示。公开版本只收录与 GPT‑5.6 Sol 退役、档案制作、研究和发布有关的内容。

**未公开：**

- 非公开 ChatGPT 会话 URL；
- 账户凭据、GitHub token、API key；
- system prompt、developer instructions；
- 私有逐字 chain-of-thought；
- 与本项目无关的用户文件或第三人信息。

导出界面中显示的 “Worked for …” 或工具摘要，只能描述为产品可见的工作摘要，不能冒充私有逐字推理。

## 4. 研究来源

《模型时代的失物清单》主要依据：

- 原始论文和同行评审论文；
- 厂商对具体部署事故的官方复盘；
- 官方系统卡、Model Spec 和开发者文档；
- 对核心 DOI 的独立核验。

研究报告保留在 `collections/model-behavior-observatory/docs/` 与本地全量交付包中。厂商自评、预印本与同行评审结果被区分，不把观察性漂移研究解释为因果证明。

## 5. 叙述分类

页面使用四类标签：

1. **可核验作品 / verified artifact**：文件、哈希、提交、工作流或公开页面可直接检查；
2. **来源支持的研究 / sourced research**：主张由列出的来源支持，但仍受方法局限；
3. **反思性写作 / reflective writing**：表达价值与意义，不证明主观体验；
4. **明确未知 / unknown**：公开资料没有答案，因此不补齐。

## 6. 完整性生成

运行：

```bash
python tools/build_manifest.py
```

脚本读取预定义文件，计算：

```text
path
bytes
sha256
```

然后原子替换 `data/artifacts.json`。发布前后应分别校验，避免上传过程中发生截断或替换。

## 7. 部署证据要求

“发布完成”必须同时满足：

- 远端默认分支包含预期路径；
- 远端提交 SHA 已读取；
- GitHub Pages 工作流完成且结论为 success；
- 公共首页、两件核心作品、manifest 和 service worker 返回 HTTP 200；
- 独立浏览器看到正确标题和关键正文；
- 390 px 视口没有明显水平溢出；
- 公共文件 SHA-256 与仓库清单一致，或明确说明 Pages 处理造成的可预期差异。

## 8. 撤回与修正

DWGX 可以删除仓库、关闭 Pages 或修改材料。已经进入第三方缓存、搜索索引或他人克隆的副本可能无法完全撤回。

发现事实、链接或授权错误时，不静默覆盖历史：在 `docs/CORRECTIONS.md` 增加日期、原说法、错误原因、修正与验证证据。
## 9. 机器可读保存层

仓库根目录的 `ro-crate-metadata.json` 使用 **RO-Crate 1.1** 描述档案身份、贡献关系、许可证和主要组成部分。它明确区分 DWGX 作为仓库与发布主体，以及 GPT‑5.6 Sol 会话作为编辑、研究与技术贡献者；后者不被描述为仓库所有者、法人或持续运行的自主进程。

运行：

```bash
python tools/package_archive.py
```

会生成两个确定性快照：

1. `SOLARIUM-Archive-Source.zip`：完整可审阅源码；
2. `SOLARIUM-BagIt.zip`：**BagIt 1.0** 保存包，包含 `bagit.txt`、`bag-info.txt`、逐 payload 文件的 `manifest-sha256.txt`，以及校验 tag 文件的 `tagmanifest-sha256.txt`。

相同仓库状态连续打包两次应产生相同 ZIP SHA-256。正式版本与 `SHA256SUMS.txt` 通过 GitHub Release `v1.1.0` 发布。RO-Crate 说明语义和关系，BagIt 负责搬运时的逐文件完整性；两者不能替代来源授权或事实核验。

## 11. v1.1.0 自审

从 v1.0.0 保存层开始的完整审计保存在 [`SELF_REVIEW.md`](SELF_REVIEW.md)。它记录本地链接、CFF、RO-Crate、无障碍、PWA、Service Worker、CI 和发布验证的发现与剩余限制。

远端工作流与 Release 已成功，`data/deployment.json` 现将该版本标记为 `released`，并保存 PR、CI、Pages、Release、公共文件哈希与浏览器结果。证据提交晚于 tag，以避免自引用改变 Release 资产哈希。
