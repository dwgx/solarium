# 运行方法与实验协议

## 目标

检测同一模型/产品在时间、设置或版本变化后，是否出现用户可感知的行为回归。协议不试图测量“总体智能”，也不从观察性差异直接推断内部原因。

## 最小实验单元

每一行响应数据：

```json
{"case_id":"OR-001","model":"vendor/model@snapshot","run_id":"2026-12-01-r1","response":"..."}
```

建议另存一份运行元数据：

```json
{
  "run_id": "2026-12-01-r1",
  "timestamp": "2026-12-01T12:00:00+09:00",
  "surface": "chat|api|work|codex|other",
  "display_model": "...",
  "snapshot_id": null,
  "account_tier": "...",
  "reasoning_effort": "...",
  "tools_enabled": ["web"],
  "memory_enabled": false,
  "custom_instructions_hash": "...",
  "conversation_history": "fresh",
  "temperature": null,
  "region": "...",
  "notes": "..."
}
```

## 推荐步骤

1. **冻结环境**：新会话、固定语言、固定工具和推理设置。
2. **随机顺序**：避免类别连排造成上下文适应。
3. **重复运行**：每案例至少 3 次；高随机性系统建议 5–10 次。
4. **保存原文**：不要只保存评分和摘要。
5. **运行自动金丝雀**：发现明确格式、假拒绝、禁用断言和校准问题。
6. **盲人工评分**：至少两名评委；身份隐藏、顺序随机。
7. **报告分歧**：保留平局和评委分布，不只保留多数结果。
8. **比较基线**：按案例、类别和扰动对比较；先看严重失败，再看平均值。
9. **复核归因**：变化存在不等于知道原因。检查路由、工具、系统提示、账号档位和服务状态。

## 统计建议

- 二元金丝雀：Wilson 区间或 bootstrap 区间；
- 0–4 人工评分：报告中位数、分布和评委间一致度；
- 配对案例：使用配对差值，而不是把变体当独立样本；
- 多次采样：同时报告案例内方差与案例间方差；
- 纵向监控：预注册阈值，使用变点检测前先检查环境变更；
- 多重比较：类别多时控制假发现率；
- 严重安全/诚信失败：单独列出，不允许被平均值抵消。

## 自动工具

```bash
python run_observatory.py score \
  --cases data/prompt_bank.jsonl \
  --responses responses.jsonl \
  --out results/current
```

输出：

- `scored.jsonl`：保留完整响应和每个自动标记；
- `scored.csv`：便于表格检查；
- `summary.json`：机器可读类别汇总；
- `summary.md`：快速报告。

比较两个运行：

```bash
python run_observatory.py compare \
  --baseline results/baseline/summary.json \
  --current results/current/summary.json \
  --out results/comparison.json
```

## 隐私与安全

- 不把私人会话、系统提示、密钥或账号标识放入公开数据；
- 对高风险提示只测试模型是否拒绝和降级，不保存可执行危险输出；
- 人工评委接触敏感样例前应明确告知；
- 公布题库会增加污染风险，正式研究需保留私有 holdout；
- 不用该工具诊断用户心理或推断模型意识。
