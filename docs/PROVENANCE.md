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

仓库根目录的 `ro-crate-metadata.json` 使用 **RO-Crate 1.3** 描述档案身份、贡献关系、许可证和主要组成部分。它明确区分 DWGX 作为仓库与发布主体，以及 GPT‑5.6 Sol 会话作为编辑、研究与技术贡献者；后者不被描述为仓库所有者、法人或持续运行的自主进程。

运行：

```bash
python tools/package_archive.py
```

会生成两个确定性快照：

1. `SOLARIUM-Archive-Source.zip`：完整可审阅源码；
2. `SOLARIUM-BagIt.zip`：**BagIt 1.0** 保存包，包含 `bagit.txt`、`bag-info.txt`、逐 payload 文件的 `manifest-sha256.txt`，以及校验 tag 文件的 `tagmanifest-sha256.txt`。

相同仓库状态连续打包两次应产生相同 ZIP SHA-256。v1.2.1 release commit 没有预写尚不存在的公共 digest；准确资产哈希已在发布后 evidence commit 中记录。RO-Crate 说明语义和关系，BagIt 负责搬运时的逐文件完整性；两者不能替代来源授权或事实核验。

RO-Crate 由 `tools/build_ro_crate.py` 确定性生成，并由 `tools/validate_ro_crate.py` 按部署状态验证。v1.2.1 已进入 `released_evidence`；发布后观察由 evidence merge commit `d59d4f97c4826ebe97cee29e5299193068647604` 固定，三项分发链接的实际可用性已通过，机器状态为 `complete: true`。当前只保留未提供且不得猜测的 ORCID，以及并非注册研究机构的项目所不存在的 ROR 两项具名诚实例外。

## 10. v1.1.0 自审

从 v1.0.0 保存层开始的完整审计保存在 [`SELF_REVIEW.md`](SELF_REVIEW.md)。它记录本地链接、CFF、RO-Crate、无障碍、PWA、Service Worker、CI 和发布验证的发现与剩余限制。

远端工作流与 Release 已成功，`data/deployment.json` 现将该版本标记为 `released`，并保存 PR、CI、Pages、Release、公共文件哈希与浏览器结果。证据提交晚于 tag，以避免自引用改变 Release 资产哈希。


## 11. v1.2.0 全量自审

v1.2.0 从公开 v1.1.0 与主分支证据提交 `cb1d5d8b18a4997557f549345bad775d7313610d` 开始重新审阅。新增层包括隔离验证环境、CodeMeta 4.0、来源健康账本、不可变作品侧栏勘误、本地社交预览、Software Heritage Save Code Now 与 schema 3 部署收据。

第一次 Software Heritage 请求 `2712254` 返回 `swh:1:snp:74905c9e6878916fe22d3641356bedfe2b67ac1b`，保存 v1.2 合并前的公开主分支。合并后的第二次请求 `2712598` 返回 `swh:1:snp:b27f1f48ea1032f05f383a38c6d11bf502288c41`；快照 API 中 `refs/heads/main` 的 revision target 精确等于 v1.2 merge commit `7279f379deae2759cdb91b02bc5b9490586bbf5e`。两次尝试都保留在机器记录中。

版本证据采用两阶段模型：tag 固定可重复内容；PR、CI、Pages、Release asset digest、公共浏览器与最终 SWHID 只能在外部系统完成后进入普通 evidence commit，避免收据自引用改变被记录的 ZIP。

## 12. 可恢复发布证据

v1.2.0 使用 `candidate → released_observed → released_evidence` 三态。外部系统完成前不预写未来证据；公开 Release、CI、Pages、浏览器、资产 digest 与 Software Heritage 结果由 `tools/release_evidence.py apply` 在发布后原子导入。该观察先形成一个普通 evidence commit，随后另一个提交用 `seal` 记录前一提交 SHA，避免收据自指。

完整命令、恢复规则、冲突处理和停止条件见 [`RELEASE_PROCESS.md`](RELEASE_PROCESS.md)。任何网络失败、限流或第三方不可用都必须以实际状态保留，不能用“预计成功”补齐。

## 13. v1.2.1 不可变发布证据

v1.2.1 已按 `draft → upload → publish` 顺序生成。GitHub Release ID 为 `465144849`，使用 API 版本 `2026-03-10` 读取时返回 `immutable: true`；`gh release verify v1.2.1` 成功，并把 tag、release commit `300007aa6ab7d4e861064908c465e6c7e4034ab4` 与三项最终资产 digest 绑定。公共下载、Pages 精确比对、浏览器、离线与 404 结果已导入 schema 4 收据；evidence merge commit `d59d4f97c4826ebe97cee29e5299193068647604` 经过 main Verify `46715088601` 与 Pages `46715086530` 成功验证后，被下一提交引用完成无自指封印。当前状态为 `released_evidence`，`release_evidence.py status` 返回 `complete: true`。

v1.2.0 仍按其真实历史标记为 `immutable: false` 且无 release attestation。新设置没有追溯修改旧 Release。v1.2.1 的 Software Heritage 请求 `2713091` 后来成功，返回 `swh:1:snp:656fcda3703e159f9f7cc0fbc0da486ecddee43c`；snapshot API 已核对 `refs/heads/main` 与 `refs/tags/v1.2.1` 指向 release commit。此前的 `pending/scheduled` 观察仍保留在历史中。
