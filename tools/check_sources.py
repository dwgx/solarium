from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "data" / "source-health.json"
REPORT = ROOT / "docs" / "SOURCE_HEALTH.md"
ALLOWED = {"healthy", "redirected", "retrieval_limited", "changed", "unavailable", "unchecked"}
LABELS = {
    "healthy": "正常",
    "redirected": "已重定向",
    "retrieval_limited": "访问受限",
    "changed": "活页已变化",
    "unavailable": "未能确认可用",
    "unchecked": "未检查",
}


def load() -> dict:
    data = json.loads(LEDGER.read_text(encoding="utf-8"))
    if data.get("schema") != 1:
        raise ValueError("unsupported source-health schema")
    seen: set[str] = set()
    for item in data.get("sources", []):
        if item["id"] in seen:
            raise ValueError(f"duplicate source id: {item['id']}")
        seen.add(item["id"])
        if item["status"] not in ALLOWED:
            raise ValueError(f"invalid status for {item['id']}: {item['status']}")
    return data


def cell(value: str) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ").strip()


def render(data: dict) -> str:
    lines = [
        "# 《有限之光》来源健康账本 / Source Health Ledger",
        "",
        f"检查时间：`{data['checked_at']}`",
        "",
        "这份账本只描述《GPT‑5.6 Sol：有限之光》十五个主要外部来源在检查时的可检索状态。它不把网页可访问等同于内容真实，也不把登录墙、反爬限制或临时限流误写成链接死亡。两件核心作品保持字节不变；后来出现的材料变化通过侧栏勘误记录。",
        "",
        "## 状态定义",
        "",
    ]
    for key, description in data["method"]["status_vocabulary"].items():
        lines.append(f"- **{LABELS[key]} / `{key}`**：{description}")
    lines.extend([
        "",
        "## 检查结果",
        "",
        "| ID | 来源 | 类型 | 状态 | 原始 URL / 当前去向 |",
        "|---|---|---|---|---|",
    ])
    for item in data["sources"]:
        route = f"<{item['original_url']}>"
        if item["effective_url"] != item["original_url"]:
            route += f" → <{item['effective_url']}>"
        lines.append(
            f"| {item['id']} | {cell(item['title'])} | `{item['source_class']}` | {LABELS[item['status']]} | {route} |"
        )
    lines.extend(["", "## 逐项观察", ""])
    for item in data["sources"]:
        lines.extend([
            f"### {item['id']} · {item['title']}",
            "",
            f"- **状态：** `{item['status']}`",
            f"- **观察证据：** {item['observed_evidence']}",
            f"- **解释边界：** {item['interpretation']}",
            "",
        ])
    lines.extend([
        "## 使用规则",
        "",
        "1. 活页文档应同时引用具体访问日期。",
        "2. `redirected` 不等于失效；它表示原始定位已不再独立存在。",
        "3. `retrieval_limited` 不等于删除或不存在。",
        "4. `changed` 要求在 `ARTIFACT_ERRATA.md` 解释对原作阅读造成的影响。",
        "5. 自动探测只能生成新观察，不能未经人工复核覆盖这份历史账本。",
        "",
        f"生成工具：`tools/check_sources.py` · 范围：`{data['scope']}`",
        "",
    ])
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate and render SOLARIUM's source-health ledger.")
    parser.add_argument("--check", action="store_true", help="fail if docs/SOURCE_HEALTH.md is not in sync")
    parser.add_argument("--stdout", action="store_true", help="write the rendered report to stdout")
    args = parser.parse_args(argv)
    data = load()
    rendered = render(data)
    if args.stdout:
        sys.stdout.write(rendered)
        return 0
    if args.check:
        if not REPORT.is_file() or REPORT.read_text(encoding="utf-8") != rendered:
            print("source health report is stale; run python tools/check_sources.py", file=sys.stderr)
            return 1
        print("source health report is current")
        return 0
    REPORT.write_text(rendered, encoding="utf-8")
    print(REPORT.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
