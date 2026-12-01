# Model Behavior Observatory

## 模型时代的失物清单

一个离线、可审计的模型行为回归工具，用来回答：**为什么能力更强的模型，可能让用户觉得更差？**

它不把模型压成一个总分，而是分别观察：过度拒绝、安全校准、谄媚、认识论完整性、不确定性、简洁、偏好多元、指令边界、产品层意识和跨扰动一致性。

## 直接打开

双击 `index.html`。网页没有外部运行时依赖，内置 55 个案例和两组人工构造演示数据。

## 文件

```text
index.html                       离线观测站
data/prompt_bank.jsonl           55 个审定案例
data/example_responses.jsonl     两组人工构造响应
src/observatory.py               自动回归金丝雀与 CLI
tests/                           单元与静态网页测试
docs/research_report.md          研究报告
docs/rubric.md                   七维人工评分量表
docs/methodology.md              纵向实验协议
docs/research_ledger.md          检索与证据账本
```

## 运行

```bash
python -m unittest discover -s tests -v

python run_observatory.py score \
  --cases data/prompt_bank.jsonl \
  --responses data/example_responses.jsonl \
  --out results/demo
```

将 `results/demo/scored.jsonl` 导入网页即可查看。

## 重要边界

- 自动标记是窄范围 canary，不是语义质量裁判。
- 演示中的 `balanced-reference` 和 `regressed-reference` 是人为构造，不代表任何真实模型。
- 观察到行为漂移不能直接证明权重、量化、安全策略或路由发生了哪一种变化。
- 正式比较应固定产品环境、重复采样、盲人工评分并保留评委分歧。

## 研究日期

资料核验截至 **2026-12-01**。完整来源与论证见 `docs/research_report.md`。
