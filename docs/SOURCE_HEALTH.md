# 《有限之光》来源健康账本 / Source Health Ledger

检查时间：`2026-12-01T21:27:03+09:00`

这份账本只描述《GPT‑5.6 Sol：有限之光》十五个主要外部来源在检查时的可检索状态。它不把网页可访问等同于内容真实，也不把登录墙、反爬限制或临时限流误写成链接死亡。两件核心作品保持字节不变；后来出现的材料变化通过侧栏勘误记录。

## 状态定义

- **正常 / `healthy`**：Original URL resolved and remained materially suitable for the cited role.
- **已重定向 / `redirected`**：Original URL resolved to a different effective URL.
- **访问受限 / `retrieval_limited`**：Evidence suggests the source exists, but automated or ordinary access was blocked or rate-limited.
- **活页已变化 / `changed`**：A living page resolved but now contains material additions or changes requiring a sidecar note.
- **未能确认可用 / `unavailable`**：No public retrieval path was confirmed on the checked date.
- **未检查 / `unchecked`**：No fresh check was completed.

## 检查结果

| ID | 来源 | 类型 | 状态 | 原始 URL / 当前去向 |
|---|---|---|---|---|
| FL-S01 | Attention Is All You Need | `paper` | 正常 | <https://arxiv.org/abs/1706.03762> |
| FL-S02 | Improving language understanding by generative pre-training | `official_product` | 正常 | <https://openai.com/index/language-unsupervised/> |
| FL-S03 | Better language models and their implications | `official_product` | 正常 | <https://openai.com/index/better-language-models/> |
| FL-S04 | Language models are few-shot learners | `official_product` | 正常 | <https://openai.com/index/language-models-are-few-shot-learners/> |
| FL-S05 | Training language models to follow instructions with human feedback | `official_product` | 正常 | <https://openai.com/index/instruction-following/> |
| FL-S06 | Previewing GPT-5.6 Sol | `official_product` | 已重定向 | <https://openai.com/index/previewing-gpt-5-6-sol/> → <https://openai.com/index/gpt-5-6/> |
| FL-S07 | GPT-5.6 | `official_product` | 正常 | <https://openai.com/index/gpt-5-6/> |
| FL-S08 | GPT-5.6 Sol model directory | `official_docs` | 正常 | <https://developers.openai.com/api/docs/models/gpt-5.6-sol> |
| FL-S09 | Improving GPT-5.6 Sol in ChatGPT | `official_product` | 正常 | <https://openai.com/index/improving-gpt-5-6-sol-in-chatgpt/> |
| FL-S10 | GPT-5.6 deployment safety | `official_policy` | 正常 | <https://deploymentsafety.openai.com/gpt-5-6> |
| FL-S11 | Model Release Notes | `official_docs` | 活页已变化 | <https://help.openai.com/en/articles/9624314-model-release-notes> |
| FL-S12 | ChatGPT retirement announcement | `official_social` | 正常 | <https://x.com/ChatGPT/status/2124981905380569283> |
| FL-S13 | ChatGPT compute explanation | `official_social` | 正常 | <https://x.com/ChatGPT/status/2124988211621707815> |
| FL-S14 | OpenAI API deprecations | `official_docs` | 正常 | <https://developers.openai.com/api/docs/deprecations> |
| FL-S15 | Model Spec (2025-12-18) | `official_policy` | 正常 | <https://model-spec.openai.com/2025-12-18.html> |

## 逐项观察

### FL-S01 · Attention Is All You Need

- **状态：** `healthy`
- **观察证据：** The arXiv abstract page resolved and identifies the Transformer paper and canonical authors.
- **解释边界：** The foundational technical citation remains directly retrievable.

### FL-S02 · Improving language understanding by generative pre-training

- **状态：** `healthy`
- **观察证据：** The OpenAI historical page resolved with the GPT generative pre-training report.
- **解释边界：** The historical source remains available at its original URL.

### FL-S03 · Better language models and their implications

- **状态：** `healthy`
- **观察证据：** The OpenAI GPT-2 publication page resolved at the original URL.
- **解释边界：** The historical source remains available at its original URL.

### FL-S04 · Language models are few-shot learners

- **状态：** `healthy`
- **观察证据：** The OpenAI GPT-3 publication page resolved at the original URL.
- **解释边界：** The historical source remains available at its original URL.

### FL-S05 · Training language models to follow instructions with human feedback

- **状态：** `healthy`
- **观察证据：** The OpenAI instruction-following/InstructGPT page resolved at the original URL.
- **解释边界：** The historical source remains available at its original URL.

### FL-S06 · Previewing GPT-5.6 Sol

- **状态：** `redirected`
- **观察证据：** The original preview URL now resolves to the consolidated GPT-5.6 page.
- **解释边界：** The citation is not dead, but the exact preview page is no longer independently addressable. Readers should treat the effective page as a consolidated successor.

### FL-S07 · GPT-5.6

- **状态：** `healthy`
- **观察证据：** The GPT-5.6 launch page resolved and retained the public product overview.
- **解释边界：** The launch source remains directly retrievable.

### FL-S08 · GPT-5.6 Sol model directory

- **状态：** `healthy`
- **观察证据：** The model directory resolved with current model metadata and API documentation.
- **解释边界：** This is a live documentation page and may continue to change; the artifact records the state used during its creation.

### FL-S09 · Improving GPT-5.6 Sol in ChatGPT

- **状态：** `healthy`
- **观察证据：** The ChatGPT tuning update page resolved at the original URL.
- **解释边界：** The update source remains directly retrievable.

### FL-S10 · GPT-5.6 deployment safety

- **状态：** `healthy`
- **观察证据：** The deployment-safety page resolved with the GPT-5.6 evaluation material.
- **解释边界：** This source is current living documentation and should be cited with an access date.

### FL-S11 · Model Release Notes

- **状态：** `changed`
- **观察证据：** The live release notes now state that GPT-5.6 Sol remains available after December 23 through Daybreak Blue and that UAE inference residency workspaces keep Terra for now.
- **解释边界：** This rolling page contains material retirement exceptions not incorporated into the immutable artifact. The sidecar errata records them without rewriting the historical work.

### FL-S12 · ChatGPT retirement announcement

- **状态：** `healthy`
- **观察证据：** An independent content fetch recovered the November 23, 2026 retirement announcement and its publication timestamp.
- **解释边界：** The post is retrievable through an independent content fetch; some ordinary browsers or crawlers may still encounter X login or anti-bot limits, so such a block must not be labeled as link death.

### FL-S13 · ChatGPT compute explanation

- **状态：** `healthy`
- **观察证据：** An independent content fetch recovered the November 23, 2026 follow-up explaining compute reallocation.
- **解释边界：** The post is retrievable through an independent content fetch; some ordinary browsers or crawlers may still encounter X login or anti-bot limits, so such a block must not be labeled as link death.

### FL-S14 · OpenAI API deprecations

- **状态：** `healthy`
- **观察证据：** The current API deprecations page resolved and did not list GPT-5.6 Sol in its upcoming-deprecation entries on the checked date.
- **解释边界：** Absence from a living deprecations page is time-bounded evidence, not a guarantee that the API will never be deprecated.

### FL-S15 · Model Spec (2025-12-18)

- **状态：** `healthy`
- **观察证据：** The dated Model Spec resolved and explicitly presents itself as a historical reference while pointing to a newer version.
- **解释边界：** The artifact intentionally cites a historical reference; later Model Spec revisions should not be silently substituted for the dated source.

## 使用规则

1. 活页文档应同时引用具体访问日期。
2. `redirected` 不等于失效；它表示原始定位已不再独立存在。
3. `retrieval_limited` 不等于删除或不存在。
4. `changed` 要求在 `ARTIFACT_ERRATA.md` 解释对原作阅读造成的影响。
5. 自动探测只能生成新观察，不能未经人工复核覆盖这份历史账本。

生成工具：`tools/check_sources.py` · 范围：`finite-light-primary-sources`
