# 长期保存与 Software Heritage

## 当前状态

### 最近一次成功快照

- **提供方：** Software Heritage
- **公开源：** <https://github.com/dwgx/solarium>
- **成功请求 ID：** `2713091`
- **快照 SWHID：** [`swh:1:snp:656fcda3703e159f9f7cc0fbc0da486ecddee43c`](https://archive.softwareheritage.org/swh:1:snp:656fcda3703e159f9f7cc0fbc0da486ecddee43c)
- **已核对主分支 revision：** [`300007aa6ab7d4e861064908c465e6c7e4034ab4`](https://archive.softwareheritage.org/api/1/revision/300007aa6ab7d4e861064908c465e6c7e4034ab4/)
- **访问状态：** `full`

上述快照对应 v1.2.1 immutable Release 合并后的公开主分支。snapshot API 同时显示 `refs/heads/main` 与 `refs/tags/v1.2.1` 指向 release commit `300007aa6ab7d4e861064908c465e6c7e4034ab4`。

### 从 pending 到 succeeded 的完整记录

请求 `2713091` 在最初 12 次有界轮询后仍为 `scheduled`，因此当时被如实记录为 `pending`，SWHID 保持 `null`。官方任务随后完成并返回上面的 SWHID；账本没有覆盖原来的等待记录，而是为同一 request ID 追加一条 `succeeded` 观察，并把 `latest` 与 `current_follow_up` 推进到已验证成功状态。

更早的请求也继续保留：第一次请求 `2712254` 返回快照 `swh:1:snp:74905c9e6878916fe22d3641356bedfe2b67ac1b`，对应 v1.2.0 审计合并前；第二次请求 `2712598` 返回快照 `swh:1:snp:b27f1f48ea1032f05f383a38c6d11bf502288c41`，并核对了 v1.2.0 release commit `7279f379deae2759cdb91b02bc5b9490586bbf5e`。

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
