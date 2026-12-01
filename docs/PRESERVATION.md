# 长期保存与 Software Heritage

## 当前状态

### 最近一次成功快照

- **提供方：** Software Heritage
- **公开源：** <https://github.com/dwgx/solarium>
- **成功请求 ID：** `2712598`
- **快照 SWHID：** [`swh:1:snp:b27f1f48ea1032f05f383a38c6d11bf502288c41`](https://archive.softwareheritage.org/swh:1:snp:b27f1f48ea1032f05f383a38c6d11bf502288c41)
- **已核对主分支 revision：** [`7279f379deae2759cdb91b02bc5b9490586bbf5e`](https://archive.softwareheritage.org/api/1/revision/7279f379deae2759cdb91b02bc5b9490586bbf5e/)

上述快照对应 v1.2.0 合并后的公开主分支，是当前最近一次已验证成功的 Software Heritage 保存结果。机器顶层状态仍为 `succeeded`，它描述最近成功快照，不覆盖下面的 pending 跟进请求。

第一次请求 `2712254` 也已成功，返回快照 `swh:1:snp:74905c9e6878916fe22d3641356bedfe2b67ac1b`，对应 v1.2.0 审计合并前的公开主分支；第二次请求 `2712598` 在合并后重新保存并核对了 release commit。两次历史都保留在机器账本中。

### v1.2.1 当前跟进请求

- **请求 ID：** `2713091`
- **状态端点：** <https://archive.softwareheritage.org/api/1/origin/save/2713091/>
- **提交时间：** `2026-12-01T17:41:47.172884+00:00`
- **最后观察：** `2026-12-01T17:46:37.666400+00:00`
- **请求状态：** `accepted`
- **任务状态：** `scheduled`
- **目标 release commit：** `300007aa6ab7d4e861064908c465e6c7e4034ab4`
- **快照 SWHID：** 未返回

请求在 12 次有界轮询后仍处于排队状态，因此机器记录标为 `pending`。这不阻止 GitHub Immutable Release 与 attestation 的证据成立，但也不能被描述为 Software Heritage 已保存成功。若官方任务后来完成，应追加新的观察并核对 snapshot API 的 `refs/heads/main` target，不覆盖这次等待记录。

机器可读状态见 [`data/software-heritage.json`](../data/software-heritage.json)。

## 为什么还要另一层保存

GitHub Pages、GitHub Release、BagIt、RO-Crate 与 Software Heritage 处理的对象不同：

- **GitHub Pages** 保存当前可浏览呈现；
- **GitHub Release** 保存版本化下载资产；
- **BagIt** 校验一次搬运包中的 payload 与 tag 文件；
- **RO-Crate** 描述对象、贡献、许可和关系；
- **Software Heritage** 以内容寻址方式保存公开源代码历史，并在成功抓取后提供标准 SWHID。

任何一层都不能单独替代其他层。

## 请求规则

1. 使用官方 **Save Code Now** 端点 <https://archive.softwareheritage.org/api/1/origin/save/doc/>。
2. 记录每次请求，不用后一次成功覆盖前一次 pending 或 failed。
3. `save_request_status=accepted` 只表示请求被接收，不等于仓库已归档。
4. 只有 `save_task_status=succeeded` 且 API 返回 `snapshot_swhid` 时，状态才能标为 `succeeded`。
5. 对关键版本还应读取 snapshot API，核对目标分支 revision 是否为预期提交。
6. Software Heritage 抓取失败、限流或排队时如实保留状态，不把等待描述为完成。
7. **SWHID 只在 API 实际返回后记录**；不得根据请求 ID、commit 或先前快照推导新的 SWHID。

## 仍存在的边界

- SWHID 固定的是归档对象，不证明网页当时的渲染像素与浏览器行为；
- 第三方网页、产品通知和 X 帖子不属于此 Git 源代码快照；
- 归档服务自身也可能延迟、限流或改变接口；
- 仓库所有权、发布授权与反思性贡献的区分仍以 [`PROVENANCE.md`](PROVENANCE.md) 为准。
