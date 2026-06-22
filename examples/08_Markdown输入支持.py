"""示例8: Markdown 输入支持（Agent系统常用）

演示规则和决策以 markdown 文档形式传递的场景：
- 规则 md 包含 ```json 代码块作为机器可读数据
- 决策 md 包含 ```json 代码块作为机器可读数据
- 可同时混用：md + JSON、md + Excel 等

Markdown 文档的优势：
- LLM 生成友好（Claude/GPT 能直接输出符合格式的 md）
- 人可读（带说明文字、表格）
- Agent 系统可解析（提取 ```json 代码块）
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from cashflow_skill import (
    calculate_cashflow,
    RuleImporter,
    parse_decision_markdown,
    parse_decision_markdown_string,
)

LOG = []
def log(msg):
    LOG.append(str(msg))
    print(msg)


# === 1. 规则 md 文件 ===
log("=" * 70)
log("1. 从规则 md 文件读取")
log("=" * 70)
rules = RuleImporter.from_markdown("规则_示例.md")
log(f"  比赛名称: {rules.competition_name}")
log(f"  场次ID:   {rules.session_id}")
log(f"  初始资本: {rules.initial_cash}W")
log(f"  长贷利率: {rules.loan.long_term_rate*100:.0f}%")
log(f"  短贷利率: {rules.loan.short_term_rate*100:.0f}%")
log(f"  厂房数:   {len(rules.factories)}")
log(f"  产线数:   {len(rules.lines)}")

# === 2. 决策 md 文件 ===
log("")
log("=" * 70)
log("2. 从决策 md 文件读取")
log("=" * 70)
decisions = parse_decision_markdown("决策_示例.md")
log(f"  解析出 {len(decisions)} 个季度")
for qn in [1, 5, 10, 15, 20]:
    d = decisions[qn]
    log(f"  Y{d.year}Q{d.quarter}: new_short_loan={d.new_short_loan}, mgmt={d.management_fee}")

# === 3. 一行调用：md + md ===
log("")
log("=" * 70)
log("3. 一行调用: calculate_cashflow(rules=md, decisions=md)")
log("=" * 70)
result = calculate_cashflow(
    rules="规则_示例.md",
    decisions="决策_示例.md",
    output_format="result",
)
md = result.to_markdown()
lines = md.split("\n")
log("\n".join(lines[:15]))
log("... (略)")
log("\n".join(lines[-5:]))

# === 4. md 字符串传入（Agent LLM 直接输出场景）===
log("")
log("=" * 70)
log("4. md 字符串传入（Agent LLM 输出场景）")
log("=" * 70)
md_text = """# 决策说明
这是 Agent LLM 生成的决策方案...

```json
{
  "1": {"year": 1, "quarter": 1, "new_short_loan": 50, "management_fee": 10},
  "2": {"year": 1, "quarter": 2, "new_short_loan": 30, "management_fee": 10},
  "3": {"year": 1, "quarter": 3, "new_short_loan": 30, "management_fee": 10},
  "4": {"year": 1, "quarter": 4, "new_short_loan": 30, "management_fee": 10}
}
```
"""
decisions_str = parse_decision_markdown_string(md_text)
log(f"  从 md 字符串解析出 {len(decisions_str)} 季度")

result2 = calculate_cashflow(
    rules="规则_示例.md",
    decisions=md_text,
    output_format="result",
)
log(f"  Y1Q1: opening={result2.quarters[0].opening_cash}, closing={result2.quarters[0].closing_cash}")

# === 5. 混合输入：md 规则 + JSON 决策 ===
log("")
log("=" * 70)
log("5. 混合输入: md规则 + JSON决策")
log("=" * 70)
result3 = calculate_cashflow(
    rules="规则_示例.md",
    decisions='{"1": {"year": 1, "quarter": 1, "new_short_loan": 100, "management_fee": 10}}',
    output_format="result",
)
log(f"  Y1Q1: opening={result3.quarters[0].opening_cash}, closing={result3.quarters[0].closing_cash}")

# === 6. 动态修改初始资金 ===
log("")
log("=" * 70)
log("6. 动态修改初始资金 (md规则 + 动态覆盖)")
log("=" * 70)
result4 = calculate_cashflow(
    rules="规则_示例.md",
    decisions="决策_示例.md",
    initial_cash=500,
    output_format="result",
)
log(f"  Y1Q1: opening={result4.quarters[0].opening_cash} (覆盖为500)")

# === 7. md 与 docx/xlsx 输入对比验证 ===
log("")
log("=" * 70)
log("7. md 输入 vs 原始 Excel 输入 结果对比")
log("=" * 70)
r_excel = calculate_cashflow(rules="规则_决策.docx", decisions="决策_测试.xlsx", output_format="result")
r_md = calculate_cashflow(rules="规则_示例.md", decisions="决策_示例.md", output_format="result")
log(f"  季度数: Excel={len(r_excel.quarters)}, MD={len(r_md.quarters)}")
all_match = True
for i in range(min(8, len(r_excel.quarters))):
    qe = r_excel.quarters[i]
    qm = r_md.quarters[i]
    if abs(qe.checkpoint_1 - qm.checkpoint_1) > 0.01:
        all_match = False
        log(f"  Q{i+1} ck1 不一致: Excel={qe.checkpoint_1} vs MD={qm.checkpoint_1}")
    if abs(qe.closing_cash - qm.closing_cash) > 0.01:
        all_match = False
        log(f"  Q{i+1} closing 不一致: Excel={qe.closing_cash} vs MD={qm.closing_cash}")
log(f"  8 季度 Excel vs MD: {'完全一致' if all_match else '存在偏差'}")

log("")
log("=" * 70)
log("示例8 完成")
log("=" * 70)

with open("ex08_result.log", "w", encoding="utf-8") as f:
    f.write("\n".join(LOG))

