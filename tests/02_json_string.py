"""场景2: JSON 字符串输入（Agent LLM 直接输出 JSON 场景）

模拟 Agent LLM 已经把规则和决策处理为 JSON 字符串后的调用。
测试 JSON 解析器对多种格式的支持。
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
    print("场景2: JSON 字符串输入")
    print("=" * 70)

    # 格式1: 嵌套标准格式
    rules_json = '{"initial_cash": 710, "loan": {"long_term_rate": 0.10, "short_term_rate": 0.05}, "management_fee": 10}'

    # 格式2: 字典格式决策
    decisions_json = """{
        "1": {"year": 1, "quarter": 1, "new_short_loan": 29, "management_fee": 10},
        "2": {"year": 1, "quarter": 2, "new_short_loan": 49, "material_cost": 63, "factory_rent": 75, "production_line_buy": 432, "processing_fee": 18, "management_fee": 10},
        "3": {"year": 1, "quarter": 3, "new_short_loan": 30, "management_fee": 10},
        "4": {"year": 1, "quarter": 4, "new_short_loan": 30, "management_fee": 10}
    }"""

    result = calculate_cashflow(
        rules=rules_json,
        decisions=decisions_json,
        output_format="result",
    )

    print(f"初始资本: {result.initial_cash}W")
    print(f"最终现金: {result.final_cash}W")
    print()
    print(f"{'季度':<8} {'期初':>8} {'ck1':>8} {'ck2':>8} {'期末':>8} {'变化':>8}")
    print("-" * 56)
    for q in result.quarters:
        print(
            f"Y{q.year}Q{q.quarter:<3} "
            f"{q.opening_cash:>8.1f} {q.checkpoint_1:>8.1f} {q.checkpoint_2:>8.1f} "
            f"{q.closing_cash:>8.1f} {q.cash_change:>+8.1f}"
        )


if __name__ == "__main__":
    main()
