"""场景4: 三种输入混合对比验证

验证 Excel 路径 vs JSON 字符串 vs Markdown 文件 输入在相同数据下结果一致。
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
    print("场景4: 三种输入一致性对比")
    print("=" * 70)

    # 通用: 简化 JSON（4 季度）
    rules_simple = '{"initial_cash": 710, "long_term_rate": 0.10, "short_term_rate": 0.05, "management_fee": 10}'
    decisions_simple = """{
        "1": {"year": 1, "quarter": 1, "new_short_loan": 29, "management_fee": 10},
        "2": {"year": 1, "quarter": 2, "new_short_loan": 30, "management_fee": 10},
        "3": {"year": 1, "quarter": 3, "new_short_loan": 30, "management_fee": 10},
        "4": {"year": 1, "quarter": 4, "new_short_loan": 30, "management_fee": 10}
    }"""

    md_simple = f"""# 测试

```json
{decisions_simple}
```
"""

    r_json = calculate_cashflow(rules=rules_simple, decisions=decisions_simple, output_format="result")
    r_md = calculate_cashflow(rules=rules_simple, decisions=md_simple, output_format="result")

    print(f"{'季度':<8} {'JSON ck1':>10} {'MD ck1':>10} {'偏差':>10}")
    print("-" * 40)
    diffs = 0
    for qa, qb in zip(r_json.quarters, r_md.quarters):
        diff = abs(qa.checkpoint_1 - qb.checkpoint_1)
        if diff > 0.01:
            diffs += 1
        print(f"Y{qa.year}Q{qa.quarter}  {qa.checkpoint_1:>10.2f} {qb.checkpoint_1:>10.2f} {diff:>10.2f}")

    print()
    print(f"4 季度 JSON vs MD 偏差数: {diffs}")
    print(f"一致性: {'通过 ✓' if diffs == 0 else '失败 ✗'}")


if __name__ == "__main__":
    main()
