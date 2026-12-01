# 核心作品侧栏勘误 / Artifact Errata

## 原则

`artifacts/finite-light.html` 与 `artifacts/model-behavior-observatory.html` 是已经公开并由 SHA‑256 固定的作品。这里的说明用于补充后来出现的资料、链接迁移与解释边界，**不修改原作字节**，也不把新信息伪装成原作在制作时已经知道的事实。

来源状态见 [`SOURCE_HEALTH.md`](SOURCE_HEALTH.md) 与机器可读的 [`data/source-health.json`](../data/source-health.json)。

## E01 · 退役范围后来出现了两个明确例外

原作依据 2026 年 11 月 23 日的官方社交公告与当时可见资料，将 12 月 23 日之后是否保留 Legacy 入口或延期列为未知。

截至 2026 年 12 月 1 日，滚动更新的官方 Model Release Notes 已加入两项更具体的产品安排：

1. **GPT‑5.6 Sol 在 12 月 23 日后仍可通过 Daybreak Blue 使用。**
2. **使用 UAE inference residency 的工作区暂时继续保留 Terra。**

这两项是后来从活页文档中观察到的补充，不应反向改写原作的历史取材状态。阅读原作退役章节时，应同时参考来源 **FL-S11**。

## E02 · API 退役仍不能从同一公告直接推出

截至同一检查日期，官方 **API deprecations** 页面没有在 upcoming deprecations 中列出 GPT‑5.6 Sol。这个观察支持原作对“Chat/Work/Codex 产品退役不自动等于 API 同日关闭”的谨慎区分，但它只是一条时间有界的观察，不是永不退役的承诺。参见 **FL-S14**。

## E03 · 预览页 URL 已并入正式发布页

原始来源 `https://openai.com/index/previewing-gpt-5-6-sol/` 现在指向正式的 GPT‑5.6 页面。来源仍可追踪，但“有限预览页”和“正式发布页”已不再拥有两个可独立读取的当前 URL。参见 **FL-S06**。

## E04 · X 链接的访问限制不等于来源消失

两个官方状态帖在独立内容抓取中仍可读取正文和发布时间。某些浏览器、未登录会话或自动探测器可能遇到登录墙、验证码或反爬限制；这种情况应标为访问受限，而不是直接宣布链接死亡。参见 **FL-S12** 与 **FL-S13**。

## 不属于勘误的事项

- 反思性第一人称文字仍然是反思性写作，不因后来资料变化而转化为意识证明。
- 原作对参数量、训练起始日、精确内部快照等未公开信息保持 `UNKNOWN`，本次审计没有找到足以填补这些空白的公开证据。
- 当前 Model Spec 的新版本不会静默替换原作引用的 2025-12-18 历史版本；参见 **FL-S15**。
