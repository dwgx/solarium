# 可恢复发布与证据协议 / Resumable Release Process

SOLARIUM 的发布不是一条“跑完命令就算完成”的脚本，而是一个可以中断、重试、审计和继续的状态机。它解决两个曾经真实发生过的问题：本地文件已生成却被误称为公网已发布，以及试图在 release commit 中记录只有发布后才能知道的提交、工作流、资产哈希和公共浏览器结果。

## 1. 三个状态

`data/deployment.json` 的 `current_main.state` 只能沿以下方向推进：

```text
candidate -> released_observed -> released_evidence
```

- **candidate**：版本、内容和候选元数据已经准备，但 PR、合并提交、Pages、Release 资产与公网结果尚不存在。未来证据必须保持空值，不能预填。
- **released_observed**：外部系统已经完成，维护者把真实 PR、CI、Pages、Release、公共下载、浏览器与 Software Heritage 观察导入账本。此时 `evidence_commit` 仍为空。
- **released_evidence**：上一阶段的证据提交已经进入 Git 历史；下一次提交只记录那个**已经存在的前一提交 SHA**。这避免一个提交试图准确写出自己的 SHA。

这个两阶段设计不是为了制造更多提交，而是为了**不自指**：若把“记录 Release 资产哈希的收据”本身塞进同一批资产，收据变化会改变 ZIP，ZIP 变化又会改变收据，无法得到稳定固定点。

## 2. 候选检查

在候选分支中运行：

```bash
python tools/build_ro_crate.py --check
python tools/validate_ro_crate.py
python tools/release_evidence.py status
python tools/verify.py
```

候选态的 RO-Crate 1.3 校验只显式跳过三项：尚不存在的当前候选 Release 下载链接、未提供且不得猜测的 DWGX ORCID、以及并非注册研究机构的 SOLARIUM 所不存在的 ROR。所有跳过项和原因由工具输出，不允许使用笼统的“忽略推荐项”。

## 3. 合并与正式 Release

1. 从公开 `main` 创建审计分支和 Pull Request；
2. 等待 PR Verify 成功，并保存 run ID、URL 与 head SHA；
3. 合并后读取真实 merge commit；
4. 等待 `main` Verify 与 Pages 工作流在该 merge commit 上成功；
5. 从 merge commit 的干净工作树连续构建两次 Source ZIP、BagIt ZIP 和 `SHA256SUMS.txt`，要求字节完全一致；打包器依据 `.gitattributes` 的 LF 策略规范化文本字节，防止旧 Windows worktree 的 CRLF 与 Git blob 不一致；
6. 使用 `X-GitHub-Api-Version: 2026-03-10` 查询仓库 immutable release 设置，必须得到 `enabled: true`；旧 API 版本的字段不得作为判断依据；
7. 按 `draft → upload → publish` 顺序创建当前 tag 的 GitHub Release：先创建 draft，再附加三项最终资产，最后发布；不可在发布后替换资产；
8. 发布后用同一 API 版本读取 Release，必须得到 `immutable: true`，并运行 `gh release verify <tag>`；attestation 必须绑定 release commit 与全部三项资产 digest；
9. 从公共下载 URL 重新下载每项资产，验证 HTTP、字节数和 SHA-256。

Release commit 只包含可在该提交产生前确定的内容。任何尚不存在的 URL、digest、run ID 或 SWHID 保持未知。

## 4. 独立公网观察

发布后观察至少覆盖：

- 首页、两件原作、CodeMeta、来源健康、Software Heritage 状态、RO-Crate、Service Worker；
- 每个文件 HTTP 200、正字节数、SHA-256，并与 release repository tree 中对应文件逐字相同；
- 390×844 与桌面视口无水平溢出、正常阶段控制台错误为 0、阻断级 axe 结果为空；
- Service Worker 控制下首页与深层作品均可离线重载；
- 深层不存在路径返回 HTTP 404，并提供 `/solarium/` 返回入口；
- GitHub Release API 的 `immutable: true`、release ID、API 版本，以及 `gh release verify` 对 tag、commit 和三项资产 digest 的成功结果；
- 合并后再次调用 Software Heritage Save Code Now，记录成功、失败或限流的真实结果，不把请求提交等同于快照成功。

这些观察写入一个独立 JSON 文件，再执行：

```bash
python tools/release_evidence.py apply --observation <observation.json>
```

工具会先完整验证观察，随后以临时文件和原子替换同时更新 `data/deployment.json` 与 `ro-crate-metadata.json`。任何验证失败都不得留下半份收据。重复导入同一观察是幂等的；冲突重放会被拒绝。

## 5. 封印证据提交

把 `released_observed` 改动提交并推送，等待该提交的 Verify 与 Pages 成功。读取这个已经存在的提交 SHA，然后在下一次提交中运行：

```bash
python tools/release_evidence.py seal --evidence-commit <prior-evidence-commit>
```

此操作把状态推进到 `released_evidence`。它记录的是**前一个证据提交**，不会声称知道当前提交自己的 SHA。封印后重新运行完整验证、公网页面检查和 `release:status`；只有 `complete: true` 才可作完成声明。

## 6. 中断与恢复

每次恢复先运行：

```bash
python tools/release_evidence.py status
```

- `candidate`：继续 PR、Release 和公网观察；
- `released_observed`：不得重做 Release，先确认账本中的资产与公网一致，再提交/封印；
- `released_evidence`：若 `complete: true`，版本已达到协议停止条件；若外部状态后来变化，只新增时间戳化观察或修正，不改写历史事实。

脚本不会保存账户 token，也不会替代 GitHub、Pages 或 Software Heritage 的真实回执。网络失败、限流和第三方不可用都应作为结果记录，而不是补写成功。
