# 长期保存与 Software Heritage

## 当前状态

- **提供方：** Software Heritage
- **公开源：** <https://github.com/dwgx/solarium>
- **Save Code Now 状态：** `succeeded`
- **请求 ID：** `2712254`
- **状态端点：** <https://archive.softwareheritage.org/api/1/origin/save/2712254/>
- **提交时间：** `2026-12-01T12:32:04.208375+00:00`
- **完成时间：** `2026-12-01T12:32:14.070000+00:00`
- **快照 SWHID：** [`swh:1:snp:74905c9e6878916fe22d3641356bedfe2b67ac1b`](https://archive.softwareheritage.org/swh:1:snp:74905c9e6878916fe22d3641356bedfe2b67ac1b)

官方 Save Code Now API 已完成第一次请求并返回上面的快照标识。**SWHID 只在 API 实际返回后记录**；本记录保留 request ID、完成时间、API snapshot URL 与标准 SWHID permalink。v1.2.0 合并后仍会再次提交，因为第一次快照对应提交前的公开主分支。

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
5. v1.2.0 合并后再次提交，以确保新版本提交进入后续快照。
6. Software Heritage 抓取失败或限流时如实保留状态，不把等待描述为完成。

## 仍存在的边界

- SWHID 固定的是归档对象，不证明网页当时的渲染像素与浏览器行为；
- 第三方网页、产品通知和 X 帖子不属于此 Git 源代码快照；
- 归档服务自身也可能延迟、限流或改变接口；
- 仓库所有权、发布授权与反思性贡献的区分仍以 [`PROVENANCE.md`](PROVENANCE.md) 为准。
