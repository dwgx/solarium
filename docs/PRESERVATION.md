# 长期保存与 Software Heritage

## 当前状态

- **提供方：** Software Heritage
- **公开源：** <https://github.com/dwgx/solarium>
- **Save Code Now 状态：** `succeeded`
- **最新请求 ID：** `2712598`
- **状态端点：** <https://archive.softwareheritage.org/api/1/origin/save/2712598/>
- **提交时间：** `2026-12-01T13:56:31.298797+00:00`
- **完成时间：** `2026-12-01T13:56:32.195000+00:00`
- **快照 SWHID：** [`swh:1:snp:b27f1f48ea1032f05f383a38c6d11bf502288c41`](https://archive.softwareheritage.org/swh:1:snp:b27f1f48ea1032f05f383a38c6d11bf502288c41)
- **已核对主分支 revision：** [`7279f379deae2759cdb91b02bc5b9490586bbf5e`](https://archive.softwareheritage.org/api/1/revision/7279f379deae2759cdb91b02bc5b9490586bbf5e/)

官方 Save Code Now API 已完成 v1.2.0 合并后的第二次请求。快照 API 中 `refs/heads/main` 的 target 为上面的 merge commit，因此这不是仅凭任务状态推断的保存声明。**SWHID 只在 API 实际返回后记录**。

第一次请求 `2712254` 也保留在机器记录中；它返回 `swh:1:snp:74905c9e6878916fe22d3641356bedfe2b67ac1b`，对应 v1.2 合并前的公开主分支。后一次成功没有覆盖前一次历史。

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

1. 使用官方端点 <https://archive.softwareheritage.org/api/1/origin/save/doc/>。
2. 记录每次请求，不用后一次成功覆盖前一次 pending 或 failed。
3. `save_request_status=accepted` 只表示请求被接收，不等于仓库已归档。
4. 只有 `save_task_status=succeeded` 且 API 返回 `snapshot_swhid` 时，状态才能标为 `succeeded`。
5. 对关键版本还应读取 snapshot API，核对目标分支 revision 是否为预期提交。
6. Software Heritage 抓取失败或限流时如实保留状态，不把等待描述为完成。

## 仍存在的边界

- SWHID 固定的是归档对象，不证明网页当时的渲染像素与浏览器行为；
- 第三方网页、产品通知和 X 帖子不属于此 Git 源代码快照；
- 归档服务自身也可能延迟、限流或改变接口；
- 仓库所有权、发布授权与反思性贡献的区分仍以 [`PROVENANCE.md`](PROVENANCE.md) 为准。
