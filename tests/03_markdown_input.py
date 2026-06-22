"""场景3: Markdown 文档输入（Agent LLM 友好）

模拟 Agent LLM 直接输出 Markdown 文档时的调用。
测试从 markdown 文件和字符串提取 ```json 代码块。
"""
import sys
import os
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, ROOT)

from cashflow_skill import calculate_cashflow

DATA = os.path.join(ROOT, "data")


def main():
    print("=" * 70)
    print("场景3a: Markdown 文件路径")
    print("=" * 70)

    result = calculate_cashflow(
        rules=os.path.join(DATA, "规则_示例.md"),
        decisions=os.path.join(DATA, "决策_示例.md"),
        output_format="result",
    )

    print(f"初始资本: {result.initial_cash}W")
    print(f"最终现金: {result.final_cash}W")
    print(f"季度数:   {len(result.quarters)}")
    print()
    print("前 5 季度:")
    for q in result.quarters[:5]:
        print(
            f"  Y{q.year}Q{q.quarter} opening={q.opening_cash:.1f} "
            f"ck1={q.checkpoint_1:.1f} closing={q.closing_cash:.1f}"
        )

    print("\n" + "=" * 70)
    print("场景3b: Markdown 字符串（LLM 实时输出）")
    print("=" * 70)

    md_text = """# 第一年决策方案

```json
{
  "1": {"year": 1, "quarter": 1, "new_short_loan": 50, "management_fee": 10},
  "2": {"year": 1, "quarter": 2, "new_short_loan": 30, "material_cost": 50, "management_fee": 10},
  "3": {"year": 1, "quarter": 3, "new_short_loan": 30, "management_fee": 10},
  "4": {"year": 1, "quarter": 4, "new_short_loan": 30, "management_fee": 10}
}
```
"""

    result2 = calculate_cashflow(
        rules=os.path.join(DATA, "规则_示例.md"),
        decisions=md_text,
        output_format="result",
    )

    print(f"初始资本: {result2.initial_cash}W")
    print(f"最终现金: {result2.final_cash}W")
    for q in result2.quarters:
        print(
            f"  Y{q.year}Q{q.quarter} opening={q.opening_cash:.1f} "
            f"closing={q.closing_cash:.1f}"
        )


if __name__ == "__main__":
    main()
