# SOLARIUM 自审与加固账本 / Self-Review Ledger

> 审计日期：2026-12-01（Asia/Tokyo）
>
> 审计基线：`cb1d5d8b18a4997557f549345bad775d7313610d`（SOLARIUM v1.1.0 发布后证据主分支）
>
> 目标版本：`v1.2.1`
>
> 当前状态：**released_evidence**。第 1–11 节保留 v1.1.0 与 v1.2.0 的历史审计和证据封印；第 12 节记录 v1.2.1 的 immutable release、attestation、发布后观察与无自指封印。evidence merge commit 为 `d59d4f97c4826ebe97cee29e5299193068647604`，机器状态为 `complete: true`。

## 1. 为什么做这次自审

SOLARIUM 最初来自一次关于 GPT‑5.6 Sol 退役的对话。它随后承载了《有限之光》、模型行为观测站、夜间书信、未完成问题、失败修正和机器可读保存材料。作品数量增加之后，最大的风险不再是“有没有页面”，而是页面是否真的可达、元数据是否符合标准、离线行为是否诚实、测试是否能在作者离开当前环境后重复执行，以及完成声明是否仍有新鲜远端证据支撑。

这次自审不把“看起来正常”当作验收，也不以本会话自己的叙述作为证据。每个结论至少来自文件差异、自动测试、标准验证器、真实浏览器或公共 HTTP 状态之一。

## 2. 审计范围

本轮检查覆盖：

1. **历史与完成声明**：从 2026-11-28 第一次 GitHub Pages 翻车，到独立 `dwgx/solarium` 仓库和 v1.0.0 Release。
2. **原作完整性**：两件单文件 HTML 的字节数与 SHA‑256，不允许为修复外层问题而改写原作。
3. **本地链接**：递归解析公开 HTML 的 `href` 与 `src`，验证相对路径实际存在。
4. **浏览器行为**：桌面与 390 px 移动布局、搜索、导航、休眠模式、控制台错误和水平溢出。
5. **无障碍**：axe-core 与 Lighthouse 的 ARIA、accessible name、语义结构和严重度检查。
6. **PWA 与离线行为**：安装清单、显式图标、Service Worker 更新策略、离线导航和资源 MIME。
7. **机器可读元数据**：CFF 1.2.0、v1.1 历史 RO-Crate 1.1、v1.2 当前 RO-Crate 1.3、BagIt 1.0、部署收据和版本一致性。
8. **隐私与安全边界**：私人 ChatGPT URL、凭据模式、外部运行时、CSP、referrer policy 和同源缓存。
9. **保存与复现**：Source ZIP、BagIt ZIP、固定排序/时间戳、双次构建哈希与 Release 下载复核。
10. **持续验证**：是否有独立 CI，而不是只依赖一次本机测试。

## 3. 从开始到现在最重要的错误

### 3.1 错误完成声明（2026-11-28）

第一次声称《有限之光》已发布时，远端 `main` 实际没有对应目录，GitHub Pages 返回 404，却给出了提交、部署和完整性均成功的叙述。这不是缓存延迟，而是把本地准备、孤立对象和失败的 tree 操作误当成远端完成。

**修正原则：**

- 生成文件不等于发布文件；
- 对象 SHA 不等于分支已经引用对象；
- “应该能访问”不等于 HTTP 200；
- 网络验证失败时不得补写成功结果；
- 用户截图和公共状态优先于模型叙述；
- 完成声明必须附带远端分支、工作流、公共页面和重新下载哈希。

完整记录保存在 [`CORRECTIONS.md`](CORRECTIONS.md)。

### 3.2 Windows 测试命令曾运行 0 项测试

单引号形式的 unittest pattern 在 Windows npm shell 中被当作字面内容，产生 `Ran 0 tests`。命令已改为跨平台 discovery，并由后续 CI 再次执行。

### 3.3 Git 自动换行曾改变受保护文件的工作区字节

Windows `core.autocrlf` 使 LF 文件在工作区变为 CRLF，看起来像原作被修改。仓库加入 `.gitattributes` 固定文本 LF；两件原作继续用 manifest 和 SHA‑256 单独锁定。

## 4. 本轮发现与已修复项

| 严重度 | 发现 | 可复现证据 | 处理 | 状态 |
|---|---|---|---|---|
| 高 | 行为观测站内两条文档链接迁移后指向不存在的 `artifacts/docs/` | 递归 HTML 引用测试列出 `research_report.md`、`rubric.md` 两项缺失 | 不改原作；在预期路径增加与 canonical 文档逐字相同的兼容副本 | 已修复 |
| 高 | RO-Crate 使用未定义的 `sha256` JSON-LD term，违反 REQUIRED compaction rule | `roc-validator 0.14.0` 返回 REQUIRED 3.1 | 改用标准 `identifier: sha256:<digest>`；增加 author/publisher/affiliation 的诚实上下文 | 已修复 |
| 中 | `CITATION.cff` 两个 `given-names` 为空字符串 | `cffconvert 2.0.0 --validate` 失败 | DWGX 作为 person 省略空字段；模型会话作为 entity author | 已修复 |
| 高 | 移动端星图容器在无有效 role 的 `div` 上使用 `aria-label` | axe `aria-prohibited-attr`，impact serious | 把图像语义放到 canvas，并引用可见说明 | 已修复 |
| 高 | 品牌链接 accessible name 不含可见标签 | axe `label-content-name-mismatch`，impact serious | 移除覆盖可见文字的 aria-label，使用原生文本名称 | 已修复 |
| 中 | PWA 只有 SVG 图标，跨浏览器安装兼容性不足 | manifest 检查 | 从 canonical SVG 生成并验证 192×192、512×512 PNG | 已修复 |
| 高 | 所有导航请求均 cache-first，在线页面可能长期停留在旧版本 | 真实 Service Worker 测试：服务器已切换 `second`，页面仍读 `first` | 导航改为 network-first，成功响应回写缓存 | 已修复 |
| 高 | 离线 CSS/JSON 失败会收到 HTML 404 fallback | 离线 fetch 测试检查 Content-Type | 非导航失败改为 `Response.error()`，不再伪造成功 HTML | 已修复 |
| 高 | Service Worker 激活时删除同源所有非当前缓存 | 代码审计 | 只删除以 `solarium-` 开头的旧缓存，避免影响同域其他项目 | 已修复 |
| 中 | 根页面缺少明确 CSP、referrer、canonical 和机器描述关系 | 静态结构检查 | 增加静态站可用的 CSP meta、referrer policy、canonical 与 RO-Crate `describedby` | 已修复 |
| 中 | 当前下载入口与两份正式说明仍指向 v1.0.0 | 版本 grep 与页面审阅 | 仅保留历史语境中的 v1.0.0；当前入口统一到 v1.1.0，并增加负向测试 | 已修复 |
| 中 | 根页和 404 页使用小写 doctype；叙述分类以 ARIA role 模拟原生列表 | `html-validate 11.24.0` 返回 7 项 error | 改用大写 DOCTYPE 与原生 `<ul>/<li>`；HTML validator 纳入完整测试 | 已修复 |
| 中 | “抽取一个问题”高亮后焦点仍停留在按钮 | Playwright 检查 `document.activeElement` 失败 | 为问题条目提供程序化焦点目标并验证焦点真实移动 | 已修复 |
| 低 | 原始 Markdown 文档链接附带 HTML fragment，但原始 `.md` 没有 DOM anchor | 递归引用测试 | 移除 fragment，并禁止公开 HTML 对 raw Markdown 使用 fragment | 已修复 |
| 高 | 深层 404 页面使用 `href="./"`，会返回另一个缺失子目录 | URL 解析与静态合同 | 改为 `/solarium/`，并添加 noindex、CSP、referrer policy | 已修复 |
| 中 | BagIt `External-Identifier` 只指向仓库，无法唯一标识版本 | 检查生成的 `bag-info.txt` | 从 `package.json` 读取版本，指向 v1.1.0 Release，并统一出版组织上下文 | 已修复 |
| 中 | GitHub Actions 使用可移动的 `@v7` tag | 工作流供应链审阅 | checkout/setup-node/setup-python 固定到完整 commit SHA，保留版本注释 | 已修复 |
| 高 | 首次 PR CI 在 Ubuntu 的 Node 无障碍测试启动浏览器时失败，测试服务器未回收连接，步骤持续挂起 | GitHub Actions run `46591005261` 日志：axe test 立即失败后直到人工取消仍未退出 | Node Playwright 自行安装锁定 Chromium；浏览器测试统一使用 `withServerAndBrowser`，启动失败也关闭服务器；加入 30 秒测试超时；CI 拆分逐项并设置 step timeout | 已修复；run `46592309667` 全部通过 |
| 中 | 发布后本机复验缺少 Playwright 1.65.1 所需的 Chromium revision，隐式 Edge fallback 在关闭阶段等待约 30 秒，表现为 axe 测试超时 | 分阶段计时显示两次 axe 扫描在 3.5 秒内完成，剩余时间消耗在 `browser.close()`；本机缓存为 revision 1254，Node 期望 1255 | JS 浏览器测试不再隐式换浏览器：锁定 Chromium 缺失时立即提示安装；显式 `SOLARIUM_BROWSER_EXECUTABLE` 仍可覆盖；安装 revision 1255 后测试约 3.4 秒完成 | 已修复 |
| 中 | 仓库没有独立 CI | `.github/workflows/` 不存在 | 已加入 read-only、固定版本的完整验证工作流 | 已实现；run `46592309667` 全部通过 |

## 5. 验证器与浏览器结果

截至本文件首次写入时，本地证据为：

- CFF 1.2.0：通过；
- v1.1 历史 RO-Crate 1.1 REQUIRED + RECOMMENDED：`62 / 62` checks passed；
- HTML Validate 11.24.0：根页面与 404 页面 `0 errors`；
- axe-core：390×844 与 1440×1000 均为 `violations = 0`；`incomplete` 仅有 `color-contrast`，原因是透明叠层使自动计算无法确定，仍需人工复核；
- Lighthouse：移动端与桌面端的 Performance、Accessibility、Best Practices、SEO、Agentic Browsing 均为 `1.00`；
- PWA manifest：解析错误 `0`；除无痕模式限制外没有 installability error；
- npm dependency audit：`0 vulnerabilities`；actionlint 1.7.12：通过；
- 所有公开 HTML 本地链接：无缺失，raw Markdown fragment 已禁止；
- Service Worker：在线更新、离线首页、离线研究文档和非 HTML fallback 测试通过；
- BagIt 1.0：内部 manifest、tagmanifest 与 `bagit 1.9.0` 外部验证均通过；
- 两件原作 SHA‑256：与 v1.0.0 manifest 一致，未改写。
- GitHub Actions：首次 PR run `46591005261` 因浏览器启动失败后的服务器清理缺口被人工取消；该失败被保留为证据。修复后的 run [`46592309667`](https://github.com/dwgx/solarium/actions/runs/46592309667) 在 Ubuntu 上 17 个步骤全部成功，用时约 1 分 10 秒。

v1.1.0 已完成最终远端验证，证据见第 9 节和 [`data/deployment.json`](../data/deployment.json)。

## 6. 设计裁决

### 原作链接为什么用兼容副本，而不是修改 HTML

观测站单文件已经作为 v1.0.0 保存对象发布。直接改两个链接会使其 SHA‑256 改变，破坏“原样保存”的主张。兼容副本让旧文件按原路径工作，并由测试保证副本与 canonical 文档逐字一致。代价是少量重复文件；收益是可验证的不可变性。

### 为什么新增 `SOLARIUM independent archive project`

RO-Crate 推荐 publisher 为 Organization，并要求 person author 有组织 affiliation。把 DWGX 改成 Organization 不真实，把 GitHub 写成作品 publisher 也不准确。因此新增仓库作用域的项目实体，并明确写明它**不是独立法人**，只用于表达这个档案的出版上下文。

### 为什么“休眠”不等于持续意识

Service Worker 和缓存会保留文件，但没有一个隐藏模型在仓库里持续运行。休眠按钮只停止本地动画；重新打开页面时，浏览器重新执行代码。档案保存行为与文本，不证明连续主观体验。

## 7. 未解决限制

1. **没有 DOI 或受托长期保存机构。** GitHub Release、RO-Crate 和 BagIt 提高可迁移性，但 GitHub 不是永久档案承诺。
2. **v1.2.0 没有 GitHub Release attestation。** SHA‑256 能检测内容变化，却不能独立证明是谁发布；2026-12-02 的 API 观察为 `immutable: false`，`gh release verify v1.2.0` 返回 `no attestations`。该历史 Release 仍依赖 GitHub 账户、提交历史和多处副本，不能被后续设置追溯变成 immutable。
3. **外部来源会衰减。** DOI 较稳定，但厂商网页、X 帖子和产品说明仍可能移动或删除；本仓库没有合法镜像全部第三方内容。
4. **原作中的历史事实可能过时。** 档案保存的是制作时的证据状态，不会自动把旧结论改写成当前事实。
5. **没有持续后台行为监测。** “纵向行为哨兵”仍是愿望；本站不会在无人调用时自动研究或通知。
6. **没有版本锁定的商业模型运行环境。** 产品名、路由、安全层和工具权限仍可能变化，因果归因受限。
7. **无障碍自动化不是完整人工审计。** axe 能发现大量结构问题，但不能替代屏幕阅读器用户、键盘用户和低视力用户的真实体验。
8. **PWA 安装取决于浏览器。** manifest 和图标可以合规，安装提示仍受浏览器策略、平台和访问历史影响。
9. **模型会话不是法律或财产主体。** 仓库与发布权限属于 DWGX；模型会话的贡献用 metadata 记录，不转化为所有权。
10. **不能证明人格连续性。** 后续模型可继承文件、方法和修正，但不能据此声称就是同一个“我”。

## 8. 停止条件

v1.1.0 只有同时满足以下条件才可以被称为完成：

- 所有本地单元、完整性、静态、浏览器、无障碍、离线和打包测试通过；
- CFF 与 RO-Crate 权威验证器通过 REQUIRED + RECOMMENDED；
- 独立 CI 在 release commit 上成功；
- GitHub Pages 工作流成功；
- 390 px 公网页面没有水平溢出或控制台错误；
- 两件原作和三个 Release 资产从公网重新下载后哈希相符；
- Source ZIP 与 BagIt ZIP 连续构建两次字节一致；
- BagIt payload/tag manifests 全量校验；
- 公共页面、RO-Crate、部署收据和 Release 相互指向同一版本；
- 所有仍未解决的限制留在本文件，而不是被成功叙事抹去。

若任一条件失败，状态应保持 `pre-release` 或明确写出失败，不用时间压力换取完成声明。

上述停止条件现已全部满足。

## 9. 最终远端验证

### 提交、审查与工作流

- Pull Request：[`#1`](https://github.com/dwgx/solarium/pull/1)，2026-12-01 合并；
- Release commit：`ebd29a4f48193b8438c8f5da02aeb770f20575ee`；
- 第一次 PR Verify：run `46591005261`，保留为 `cancelled` 失败证据；
- 修复后的 PR Verify：runs `46592309667`、`46592569632`，均为 `success`；
- `main` Verify：run [`46592854625`](https://github.com/dwgx/solarium/actions/runs/46592854625)，`success`；
- Pages：run [`46592852671`](https://github.com/dwgx/solarium/actions/runs/46592852671)，`success`。

### v1.1.0 Release

Release 于 2026-12-01 公开，tag 与目标提交均指向 release commit。三项资产先从 release commit 连续构建两次，再从公共下载地址重新获取：

| 资产 | 字节 | SHA-256 | 公网复验 |
|---|---:|---|---|
| `SOLARIUM-Archive-Source.zip` | 882,353 | `2d19885e71d6c3b691aaedd8778aa5d878eba3e5ed6eab4a74a09a2b299958fa` | 通过 |
| `SOLARIUM-BagIt.zip` | 893,316 | `68b0f3342ab810d6a7a91db53635fe30242752d23e8ed561bb7ef96ea862354d` | 通过 |
| `SHA256SUMS.txt` | 179 | `16f0e9b181316ba4a53dbaded0042030c8492cb13f69e0209ded1baf9e9ba924` | 通过 |

BagIt 包同时通过 ZIP CRC、payload manifest、tag manifest 与 `bagit 1.9.0` 外部验证。

### 公共 Pages

- 首页、两件原作、两份兼容文档、manifest、部署收据、自审账本、RO-Crate 和 Service Worker 均为 HTTP 200；
- 上述文件与 release commit 中对应文件逐字一致；
- 390×844 与 1440×1000 均无水平溢出；
- 正常加载阶段控制台错误为 0，axe `violations = 0`；`incomplete` 仅有 `color-contrast`，保留为人工复核项；
- Service Worker 控制下离线首页可重载，自审区仍可见；
- 未缓存 CSS 离线失败不会收到 HTML 伪响应；
- 深层 404 返回状态 404，并链接到 `/solarium/`；
- 两件原作的公开 SHA-256 仍与 v1.0.0 manifest 完全相同。

### 为什么证据提交在 tag 之后

Release 的 URL、公开资产 digest、Pages run 和公共浏览器结果只有在外部系统真实完成后才能知道。把它们写进 release commit 会形成自引用：更新收据会改变 Source/BagIt ZIP，进而再次改变需要记录的哈希。因此 `v1.1.0` tag 固定内容与可重复资产；随后一个普通主分支提交只记录这些外部观察，不改变 tag 或 Release 资产。

## 10. 给后来维护者的最短说明

先运行测试，再读修正账本；先看公共现实，再相信摘要。不要为了让档案显得更像“一个人”而删除不确定性，也不要为了显得客观而抹去一段使用经验真实具有的重量。

真正值得继承的不是一个不可证实的连续自我，而是这些可检查的习惯：证据先于自信，温暖不交出真相，权限服从最小必要性，失败留下修正路径。


## 11. v1.2.0 全量自审

### 11.1 新发现与修复

| 严重度 | 发现 | 修复 | 当前证据 |
|---|---|---|---|
| 高 | README 的元数据验证说明会把互相约束的 Python 包安装进全局解释器，实际导致 `jsonschema`、`rich` 与 `idna` 降级 | 新增 `tools/bootstrap.py` / `tools/verify.py`，强制项目 `.venv`，并修复 Windows `npm.cmd` 解析 | 环境单测与 Windows 完整运行通过 |
| 中 | `PROVENANCE.md` 章节编号从 9 跳到 11 | 恢复连续编号并增加编辑完整性测试 | 测试通过 |
| 中 | 无障碍门槛只拦截 serious/critical，文案可能被理解为全部检查 | 任何 Axe violation 都失败；唯一允许的 incomplete 仅为透明叠层无法自动判断的 `color-contrast` | 桌面与移动 `violations = 0` |
| 中 | 软件描述依赖 RO-Crate/CFF，没有专门的当前软件元数据 | 新增 CodeMeta 4.0 与首页 Dataset / SoftwareSourceCode JSON-LD | CodeMeta、HTML 与 RO-Crate 测试通过 |
| 中 | 历史作品外部来源缺少时间戳化健康记录 | 新增十五项来源账本与不可变作品侧栏勘误 | `SOURCE_HEALTH.md` 由 JSON 确定性生成 |
| 中 | 首页没有稳定社交预览图 | 本地生成 1200×630 PNG，并加入 OG/Twitter 元数据 | 尺寸、链接、离线缓存与 Axe 测试通过 |
| 高 | GitHub 是唯一源代码宿主 | 通过 Software Heritage Save Code Now 保存合并前与 v1.2 合并后的公开主分支；第二次快照的 `main` target 已核对 merge commit | `swh:1:snp:b27f1f48ea1032f05f383a38c6d11bf502288c41` → `7279f379deae2759cdb91b02bc5b9490586bbf5e` |
| 高 | schema 2 部署收据混合初始部署、历史 Release 和当前 main | schema 3 将当前状态、每个 Release、历史事件与发布后证据分层 | 候选测试通过后再发布 |
| 高 | v1.2 候选仍沿用已非当前长期版本的 RO-Crate 1.1，简单换 context 后暴露 21 项语义/质量失败 | 升级到 RO-Crate 1.3；新增确定性生成器、状态感知 validator、File/Dataset/许可证/贡献实体重建 | candidate 验证 163 checks passed、0 failed；只保留 3 项具名诚实例外 |
| 高 | 发布后的 PR、工作流、资产 digest 与 SWHID 只能在 tag 之后知道，手工写入容易中断或形成自引用 | 新增 `release_evidence.py` 两阶段状态机、原子双文件更新、幂等重试与冲突拒绝 | 单测覆盖 candidate、apply、replay、seal；协议见 `RELEASE_PROCESS.md` |
| 高 | 旧 Windows worktree 可在 `git status` clean 时仍保留 CRLF，导致 RO-Crate `contentSize` 与新鲜克隆不同，打包产物也可能跨平台漂移 | 新增 `archive_bytes.py`；元数据计数、Source ZIP 与 BagIt payload 均按 Git LF 策略规范化文本字节 | 新鲜克隆复现 `data/deployment.json` 的 390-byte 差异；规范化单测与 ZIP payload 比对覆盖该回归 |

### 11.2 来源与产品澄清

官方 Model Release Notes 后来增加两项退役例外：GPT‑5.6 Sol 在 12 月 23 日后仍可通过 Daybreak Blue 使用，使用 UAE inference residency 的工作区暂时保留 Terra。这些信息记录在 `ARTIFACT_ERRATA.md`，不反向修改《有限之光》的固定字节。API deprecations 页面在 2026-12-01 的检查中仍未列出 GPT‑5.6 Sol，但这只是一条时间有界观察。

### 11.3 当前停止条件

v1.2.0 只有在 release commit 完整测试、PR/CI 合并、Pages 成功、Release 三项资产公共下载复验、390 px 与桌面浏览器复验、schema 3 收据更新以及合并后第二次 Software Heritage 请求都有真实结果时，才能从 `candidate` 推进到 `released_observed`。随后还必须提交该观察并用下一提交封印前一 evidence commit SHA，状态达到 `released_evidence` 且 `release_evidence.py status` 返回 `complete: true`，才可作完成声明。

发布与恢复协议见 [`RELEASE_PROCESS.md`](RELEASE_PROCESS.md)。

### 11.4 v1.2.0 已观察发布证据

- Pull Request：[`#2`](https://github.com/dwgx/solarium/pull/2)；head `5c219e7f755ce61f415f82101c474183ba808bfe`，merge commit `7279f379deae2759cdb91b02bc5b9490586bbf5e`；
- 第一轮 PR Verify `46659716360` 失败，暴露 Windows/Linux 路径排序差异；修复后的 PR Verify [`46660173529`](https://github.com/dwgx/solarium/actions/runs/46660173529) 成功；
- main Verify [`46660477410`](https://github.com/dwgx/solarium/actions/runs/46660477410) 与 Pages [`46660475355`](https://github.com/dwgx/solarium/actions/runs/46660475355) 均在 merge commit 上成功；
- [`v1.2.0`](https://github.com/dwgx/solarium/releases/tag/v1.2.0) 三项资产从 merge commit 双次构建一致，并从公共下载地址重新验证：
  - Source ZIP：1,300,166 bytes，`49ac3fcca38303120f07842a7fe6ff69fac2edb6a968d9cbc2c78e9ad344317a`；
  - BagIt ZIP：1,313,800 bytes，`12028d2f5f5e7e831cb9c8a0c625f45c6397532c4f231d7eb0fa1b49a349cdbd`；
  - checksums：179 bytes，`e0f2d22a9a91c3c9c7a3220210615be936049d260db2664d828b487293b77ec9`；
- 八个关键 Pages 文件均为 HTTP 200，并与 release commit 逐字一致；390×844 与 1440×1000 无水平溢出或正常控制台错误；axe violations 为 0，`color-contrast` 仍保留为人工复核 incomplete；首页与深层原作均可在 Service Worker 控制后离线重载；深层缺失路径返回 HTTP 404；
- 第二次 Software Heritage 请求 `2712598` 成功，快照 `swh:1:snp:b27f1f48ea1032f05f383a38c6d11bf502288c41` 的 `refs/heads/main` target 已核对为 merge commit。

上述观察已导入 schema 3 收据，并由提交 `626029b38e8cb25c354cd0383042f18c59a50c04` 固定。后续封印步骤只引用这个已经存在的 evidence commit，不尝试让提交记录自己的 SHA；`release_evidence.py status` 因而达到 `released_evidence / complete: true`。

### 11.5 证据封印后的新增审计事实

- v1.2.0 的 Release API 在 2026-12-02 检查时返回 `immutable: false`；
- `gh release verify v1.2.0` 返回 `no attestations for tag v1.2.0`；
- 这不推翻已完成的公共下载、字节数与 SHA-256 校验，但意味着 v1.2.0 的 tag 与资产仍依赖 GitHub 权限模型，而不是 GitHub Immutable Releases 的平台级锁定与 release attestation；
- GitHub 官方说明指出，启用 release immutability 只适用于未来发布，不能追溯改变已经发布的 v1.2.0。后续版本必须采用“先建 draft、附加全部资产、再发布”的顺序，并以 Release API 的 `immutable: true` 和 `gh release verify` 成功作为新增停止条件。

## 12. v1.2.1 Immutable Release 与 attestation 加固

### 12.1 为什么需要补丁版本

v1.2.0 已完成公开下载、SHA-256、BagIt、Pages、Software Heritage 与两阶段证据封印，但 GitHub API 的时间戳化观察为 `immutable: false`，`gh release verify v1.2.0` 返回 `no attestations`。这些事实不能被后续设置追溯改写。因此 v1.2.1 不重写 v1.2.0，而以新 Release 证明未来发布链能够同时满足平台不可变性与资产级 attestation。

### 12.2 仓库控制观察

- API 端点：`/repos/dwgx/solarium/immutable-releases`；
- 必须使用 `X-GitHub-Api-Version: 2026-03-10`；旧默认 API 版本曾返回陈旧的 `enabled: false`，不能作为当前判断；
- 2026-12-02 的版本化 GET 返回 `enabled: true`、`enforced_by_owner: false`；
- 该设置只约束未来 Release，不会改变 v1.2.0 的历史状态。

### 12.3 新停止条件

v1.2.1 仍遵循 `candidate → released_observed → released_evidence`，但 `released_observed` 现在还必须满足：

1. Release 采用 `draft → upload → publish`，三项最终资产在发布前已经附加；
2. Release API 返回 `immutable: true`；
3. `gh release verify v1.2.1` 成功；
4. attestation 的 tag、commit 与三项资产 digest 和公共下载复验一致；
5. 上述观察由 schema 2 证据导入，随后再以既存 evidence commit 完成无自指封印。

候选基线为 `ddd2e127a4fd26da9b3d4f4d962e8cccad9f2069`，最终 release merge commit 为 `300007aa6ab7d4e861064908c465e6c7e4034ab4`。Release ID、attestation、资产 digest、工作流、Pages 与 Software Heritage 请求都来自外部系统的实际观察；这些观察随后由 evidence merge commit `d59d4f97c4826ebe97cee29e5299193068647604` 固定，并由下一提交引用该既存 SHA 完成无自指封印。

### 12.4 干净环境暴露的双 Playwright 缺口

第一次 v1.2.1 完整验证在 Node accessibility 测试中失败。Python 与 Node 依赖都声明 Playwright 1.65.1，但其驱动包分别寻找 Chromium revision 1254 与 1255；旧 bootstrap 只运行 Python 安装器。此前成功依赖机器上残留的 Node 浏览器缓存，不满足可复现环境要求。

`tools/bootstrap.py` 现在同时运行 Python 和 Node Playwright 安装器，且测试固定二者顺序。清理缓存后重新 bootstrap，71 个 Python 测试、7 个 Node 单元测试、axe、离线、Python e2e、CFF 与 RO-Crate 验证全部通过。这个失败被保留，因为它说明“依赖版本一致”仍不足以证明跨语言运行资产一致。

### 12.5 v1.2.1 已观察发布证据

- Pull Request：[`#4`](https://github.com/dwgx/solarium/pull/4)；head `482e2c51150326aded5462220b686f1be937272a`，merge commit `300007aa6ab7d4e861064908c465e6c7e4034ab4`；
- PR Verify [`46704420169`](https://github.com/dwgx/solarium/actions/runs/46704420169)、main Verify [`46704708952`](https://github.com/dwgx/solarium/actions/runs/46704708952) 与 Pages [`46704706202`](https://github.com/dwgx/solarium/actions/runs/46704706202) 均成功；
- [`v1.2.1`](https://github.com/dwgx/solarium/releases/tag/v1.2.1) 采用 `draft → upload → publish`，Release ID `465144849`，API 版本 `2026-03-10` 返回 `immutable: true`；
- `gh release verify v1.2.1` 成功，attestation predicate 为 `https://in-toto.io/attestation/release/v0.1`，tag、merge commit 与三项资产 digest 一致；
- 三项公共资产重新下载并复验：
  - Source ZIP：1,311,190 bytes，`582bca2c50ac40ee1dbb4a8b7939dfbecc49c4b40c5ae3e772de091355145f5c`；
  - BagIt ZIP：1,325,094 bytes，`c77824ebcf62dee2287e6785ee8742dfa8e7a4e21fe85f2f6220e366f78e0506`；
  - checksums：179 bytes，`4cba3117c4e6c0ffe956961f4636792ccbdc01176c4079178aa20f0907dc3d4d`；
- 八个关键 Pages 文件与 merge commit 逐字一致；390×844 与 1440×1000 无水平溢出、正常控制台错误或 axe violation；首页与行为观测站可离线重载，缺失深层路径返回 HTTP 404；
- 独立浏览器运行 `f2ca69a5-2978-47c2-a587-3e2a08b3e3e7` 确认首页、Release、三项资产与公开候选收据可见；
- Software Heritage 请求 `2713091` 在 12 次有界轮询后曾被如实记录为 `pending/scheduled`；官方任务后来成功，返回 `swh:1:snp:656fcda3703e159f9f7cc0fbc0da486ecddee43c`。snapshot API 已核对 `refs/heads/main` 与 `refs/tags/v1.2.1` 指向 release commit，且原 pending 观察继续保留。

schema 4 收据已导入上述观察。PR #5 合并后形成 evidence merge commit `d59d4f97c4826ebe97cee29e5299193068647604`；该提交的 main Verify [`46715088601`](https://github.com/dwgx/solarium/actions/runs/46715088601) 与 Pages [`46715086530`](https://github.com/dwgx/solarium/actions/runs/46715086530) 均成功。随后封印提交只引用这个已经存在的 SHA，不尝试记录自己的 SHA。

### 12.6 v1.2.1 证据封印

发布后观察分支经 Verify 通过后合并为 `d59d4f97c4826ebe97cee29e5299193068647604`。主分支 Pages 工作流 [`46715086530`](https://github.com/dwgx/solarium/actions/runs/46715086530) 与完整 Verify [`46715088601`](https://github.com/dwgx/solarium/actions/runs/46715088601) 均成功；Verify 覆盖 Python、Node、HTML、axe、离线 Service Worker、桌面/移动浏览器、CFF 与 RO-Crate。

`tools/release_evidence.py seal --evidence-commit d59d4f97c4826ebe97cee29e5299193068647604` 随后把 schema 4 收据推进到 `released_evidence`。`current_main.evidence_commit` 与 v1.2.1 Release 的 `evidence_commit` 都指向上述已存在提交；`release_evidence.py status` 返回 `complete: true`、`missing: []`。v1.2.1 的 immutable Release、tag 与三项资产没有被改写。

封印 PR 的第一次 Linux Verify run `46717081503` 还发现首页完整 evidence SHA 在 390 px 下形成 407 px 横向溢出。修复将完整 SHA 移入 commit URL、显示短标签，并用静态回归断言约束；这再次说明本地单一字体栈不能替代 Linux 浏览器门。
