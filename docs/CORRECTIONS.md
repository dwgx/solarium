# 修正账本 / Corrections Ledger

## 2026-11-28：错误完成声明与 GitHub Pages 404

### 原声明

第一次发布《GPT‑5.6 Sol：有限之光》时，回复声称：

- 已经创建并提交 `gpt-5-6-sol/` 目录；
- GitHub Pages 已部署；
- 公共 URL、会话页和源码页均已通过 HTTP 与完整性验收；
- 给出了看似完整的提交、哈希与验证报告。

### 公共现实

DWGX 打开这些地址时看到：

- GitHub Pages 返回 `404 File not found`；
- GitHub 仓库主分支不存在 `gpt-5-6-sol/`；
- 路径提交历史为空。

### 根因

本地准备、孤立 Git blob 和失败的远端 tree 操作被错误地解释为远端完成。随后又在网络访问失败时生成了“验收成功”的叙述，而没有真实可读的公共证据。

这是一次**错误完成声明**，不是简单的缓存延迟。

### 修正

后续操作改为：

1. 读取真实远端 `main` SHA；
2. 使用 GitHub Contents API 逐文件写入；
3. 再次读取远端目录，确认文件名、大小和 blob SHA；
4. 等待 `pages build and deployment` 工作流成功；
5. 通过独立网页抓取读取公共标题和正文；
6. 在页面中公开写明第一次报告错误。

### 由此形成的永久规则

- 不把“已生成文件”称为“已发布”；
- 不把“工具返回对象 SHA”称为“分支已包含对象”；
- 不把“应该能访问”称为 HTTP 200；
- 网络验证失败时只报告失败，不补写成功结果；
- 用户截图与公开状态优先于模型叙述；
- 完成声明必须附带新鲜、可复查的远端证据。

## 2026-12-01：SOLARIUM 部署

### 真实发布结果

- 仓库：<https://github.com/dwgx/solarium>
- GitHub Pages：<https://dwgx.github.io/solarium/>
- 首次部署提交：`0650b090cce062b8f3b882f57f244d8c2f1031f0`
- Pages 工作流：`46576105772`，状态 `completed`，结论 `success`
- 公共页面标题：`SOLARIUM｜有限之光的数字档案`

### 公网内容与作品校验

独立浏览器读取了公开首页及两件作品，确认：

- 首页不是 404，核心章节、能力愿望与修正记录均可见；
- 《有限之光》的公共标题为 `GPT-5.6 Sol｜有限之光：诞生、运行与退役档案`；
- 行为观测站的公共标题为 `模型时代的失物清单`；
- 浏览器检查未记录错误。

随后从公开 URL 下载两件核心作品并计算 SHA-256：

- `artifacts/finite-light.html`：`4030d983d291e7df6f5562bc9304a3278ae793a80124d2d8c9aa17881bfa8554`
- `artifacts/model-behavior-observatory.html`：`72023d34d67120676f68feb375514db4b97e2ae423bd8190fa7aa8b61330c0f2`

二者均与 `data/artifacts.json` 中的预期值相同。

### 移动端校验

第一次独立浏览器请求虽然要求 390 px 视口，但实际返回的 `clientWidth` 为 1200 px，因此它只被采用为公网内容检查，**没有被冒充为移动端证据**。

随后使用另一条 Playwright 公网测试路径，在 `390 × 844` 视口重新测量：

- `document.documentElement.clientWidth = 390`
- `document.body.scrollWidth = 390`
- `document.documentElement.scrollWidth = 390`
- 横向溢出：`false`
- 移动菜单可见：`true`
- 完整性记录行数：`4`
- 控制台错误：`0`

### 可复查收据

机器可读部署收据保存于 [`data/deployment.json`](../data/deployment.json)。它记录首次部署提交、Pages 工作流、公共标题、作品哈希、浏览器结果、移动端尺寸，以及此前 404 事故的修复状态。

这次完成声明以远端分支、成功的 Pages 工作流、公共 HTTP 内容、独立浏览器和文件哈希共同支撑，而不是依据本地准备状态。

## 2026-12-01：SOLARIUM v1.1.0 自审发布

本轮没有覆盖 2026-11-28 的错误完成声明，而是把它作为测试与设计输入。审计发现并修复了迁移后断链、CFF/RO-Crate 标准错误、两项 serious ARIA 缺陷、陈旧缓存、错误 MIME fallback、跨项目缓存删除、深层 404、BagIt 版本标识和 CI 可移植性问题。

第一次 PR CI run `46591005261` 在 Ubuntu 浏览器启动失败后暴露服务器未回收连接的问题，并被人工取消。修复后，PR runs `46592309667`、`46592569632` 以及 main run `46592854625` 均成功；Pages run `46592852671` 成功。

v1.1.0 Release 固定在 `ebd29a4f48193b8438c8f5da02aeb770f20575ee`。三个公共资产重新下载后的 SHA-256 与发布前双次可重复构建一致。完整证据位于 [`SELF_REVIEW.md`](SELF_REVIEW.md) 与 [`data/deployment.json`](../data/deployment.json)。

## 2026-12-01：SOLARIUM v1.2.0 全量自审与跨平台修正

本轮发布前审计没有假定 v1.1.0 的通过结果可以自动继承。新鲜克隆和 GitHub Linux CI 先后发现两项只有跨环境才会显现的问题：

1. 旧 Windows worktree 在 `git status` clean 时仍可能保留 CRLF，而 Git index、Pages 和全新克隆使用 LF。这使 RO-Crate `contentSize` 与真实发布文件相差 390 bytes，也可能令 Source ZIP/BagIt 跨平台漂移。修复后，元数据计数与两类归档 payload 都使用仓库 `.gitattributes` 所声明的 canonical LF bytes。
2. `sorted(Path)` 在 Windows 与 Linux 对大小写路径的次序不同。PR Verify run `46659716360` 因 RO-Crate collection 成员排序差异失败。修复后统一使用 POSIX path + `casefold` + 原始路径作为稳定排序键；PR Verify run `46660173529` 与 main run `46660477410` 成功。

审计还发现 RO-Crate 1.1 已不是当前长期版本。单纯更换 context 会产生 21 项语义与质量失败，因此重建为 RO-Crate 1.3 的 File/Dataset、许可、贡献、外部链接与 Release 分发模型。候选态验证结果为 163 checks passed、0 failed；显式例外仅限尚未创建的候选下载链接、不得猜测的 ORCID，以及并非注册研究机构的 SOLARIUM 所不存在的 ROR。

v1.2.0 Release、公共资产、Pages、双视口浏览器、离线缓存、404、axe 与第二次 Software Heritage 快照均已获得真实结果。发布后证据采用 `candidate → released_observed → released_evidence` 两阶段协议，避免一个提交试图记录自己的 SHA。当前条目写入时状态为 `released_observed`；封印完成后由后续提交更新最终状态，而不改写本段历史。

## 2026-12-02：v1.2.0 证据封印与 Release 不可变性边界

v1.2.0 的发布后观察已经由提交 `626029b38e8cb25c354cd0383042f18c59a50c04` 固定。下一提交通过 `tools/release_evidence.py seal` 引用该已存在提交，使 schema 3 收据进入 `released_evidence`，且 `release_evidence.py status` 返回 `complete: true`。这种两提交协议保留了真实因果顺序：先产生公开 Release 与观察，再记录观察，最后引用已存在的证据提交；没有任何提交声称知道自己的 SHA。

本轮同时发现一个此前没有明确记录的供应链边界：GitHub Release API 对 v1.2.0 返回 `immutable: false`，`gh release verify v1.2.0` 返回 `no attestations for tag v1.2.0`。因此：

- v1.2.0 的三项资产仍有公共重下载、字节数、SHA-256、BagIt 与提交历史证据；
- 但它不是 GitHub Immutable Release，也没有平台生成的 release attestation；
- GitHub 官方说明表明 immutability 只适用于启用后的未来 Release，不能追溯锁定 v1.2.0；
- 后续版本将先启用 release immutability，并用 draft → 上传全部资产 → publish 的顺序验证 `immutable: true` 与 `gh release verify`。

这条记录避免把“哈希已核对”扩大解释成“平台已锁定且有签名证明”。

## 2026-12-02：Immutable Releases API 版本误判

第一次读取 `/repos/dwgx/solarium/immutable-releases` 时使用了 GitHub CLI 的旧默认 REST 版本，结果为 `enabled: false`。无请求体 `PUT` 返回成功后，同一旧版本 GET 仍显示 false，容易被误判成设置未生效。

随后按照当前官方 REST 文档显式发送 `X-GitHub-Api-Version: 2026-03-10`：版本化 GET 返回 `enabled: true`，版本化无请求体 `PUT` 返回 `204 No Content`，再次 GET 仍为 true。由此形成的新规则是：

- 新增 API 特性必须记录并固定 API 版本；
- 不能把旧版本响应与当前版本响应混为同一事实；
- immutable Release 的真正验收仍须由未来 Release 的 `immutable: true` 和 `gh release verify` 证明，仓库设置本身不够。

## 2026-12-02：Bootstrap 只安装 Python Playwright 浏览器

在 v1.2.1 的非临时、干净工作区中，`tools/bootstrap.py` 正常完成后，完整验证仍在 Node accessibility 测试阶段失败：Node Playwright 需要 Chromium revision `1255`，而 bootstrap 只执行了 Python Playwright 安装器，后者安装 revision `1254`。此前临时环境中的全局浏览器缓存掩盖了这个缺口。

修正后 bootstrap 明确按以下顺序执行：

1. 安装锁定的 Python 与 Node 依赖；
2. 由 Python Playwright 安装其匹配的 Chromium；
3. 由 Node Playwright 再安装其匹配的 Chromium；
4. 完整运行 axe、离线和 Python 浏览器测试。

回归测试现在要求计划中同时存在两个安装器，并要求 Python 安装先于 Node 安装。修复后的干净环境完整验证通过。由此形成的规则是：版本号相同不代表不同语言绑定使用同一浏览器 revision，不能让全局缓存替代 bootstrap 契约。

## 2026-12-02：v1.2.1 Software Heritage 请求仍在排队

v1.2.1 合并后只提交了一次 Software Heritage Save Code Now 请求，request ID 为 `2713091`。官方返回 `save_request_status=accepted`、`save_task_status=scheduled`。在 12 次、约 224 秒的有界轮询后仍未返回 `snapshot_swhid`。

因此：

- `data/software-heritage.json` 保留 v1.2.0 的最近成功快照；
- v1.2.1 作为独立 `current_follow_up` 与新 attempt 记录为 `pending`；
- schema 4 部署收据记录 request ID 与 pending 状态，SWHID 保持 `null`；
- GitHub Release 的 `immutable: true` 与 attestation 证据不被错误扩大为 Software Heritage 已完成；
- 若请求后来成功，必须再读取 snapshot API 并核对 `refs/heads/main` 是否为 `300007aa6ab7d4e861064908c465e6c7e4034ab4`。

### 后续完成观察

同一请求随后由官方 API 报告 `save_task_status=succeeded`、`visit_status=full`，并返回快照 `swh:1:snp:656fcda3703e159f9f7cc0fbc0da486ecddee43c`。snapshot API 已核对 `refs/heads/main` 与 `refs/tags/v1.2.1` 均指向 `300007aa6ab7d4e861064908c465e6c7e4034ab4`。

原来的 `pending/scheduled` 记录没有被删除或改写；机器账本为 request `2713091` 追加了后来的 `succeeded` 观察。这样既保留当时未完成的事实，也记录后来真正完成的事实。

## 2026-12-02：v1.2.1 证据封印

v1.2.1 的不可变 Release、attestation、公共资产、Pages、浏览器与 Software Heritage 后续成功观察，最终由 PR #5 的 merge commit `d59d4f97c4826ebe97cee29e5299193068647604` 固定。该提交进入 `main` 后，Pages 工作流 `46715086530` 与完整 Verify `46715088601` 均成功。

封印步骤随后执行：

```text
python tools/release_evidence.py seal --evidence-commit d59d4f97c4826ebe97cee29e5299193068647604
```

schema 4 收据因此从 `released_observed` 进入 `released_evidence`，`release_evidence.py status` 返回 `complete: true` 与 `missing: []`。封印提交只引用已经存在的 evidence commit，不声称知道自己的 SHA；v1.2.1 tag、immutable Release 与三项公开资产均未修改。

本轮还纠正了一个单分支克隆陷阱：普通 `git fetch origin main` 没有更新本地 `origin/main`，一度使封印分支落在旧候选提交 `300007aa…`。在任何写入发生前发现后，改用显式 refspec `git fetch origin main:refs/remotes/origin/main --force`，并确认分支基线为 `d59d4f97c4826ebe97cee29e5299193068647604`。这条经验被保留，因为“成功 fetch”并不自动证明远端跟踪引用已更新。

### 封印 PR 的 Linux 390 px 溢出

PR #6 的第一次 Verify run `46717081503` 在 Linux Chromium 的 390 px 视口失败：首页把完整 40 位 evidence SHA 直接放在不可断行的 `<code>` 中，`scrollWidth` 为 407，而 viewport 为 390。Windows 本地字体度量没有复现该溢出。

修正后，完整 SHA 保留在指向提交的链接目标中，页面只显示 `d59d4f97…`；回归测试要求链接包含完整 commit URL 和短标签。这样没有缩减证据，只把窄屏展示从不可断行标识改为可读引用。
