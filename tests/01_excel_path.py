"""场景1: Excel + DOCX 文件路径输入（传统流程）

模拟用户上传了规则 DOCX 和决策 Excel 时的调用方式。
这是 baseline 场景，必须通过才能确认其他场景有效。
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
    print("场景1: Excel + DOCX 文件路径")
    print("=" * 70)

    result = calculate_cashflow(
        rules=os.path.join(DATA, "规则_决策.docx"),
        decisions=os.path.join(DATA, "决策_测试.xlsx"),
        use_expected_opening=False,
        output_format="result",
    )

    print(f"初始资本: {result.initial_cash}W")
    print(f"最终现金: {result.final_cash}W")
    print(f"季度数:   {len(result.quarters)}")
    print()
    print(f"{'季度':<8} {'期初':>8} {'ck1':>8} {'ck2':>8} {'期末':>8} {'变化':>8}")
    print("-" * 56)
    for q in result.quarters:
        print(
            f"Y{q.year}Q{q.quarter:<3} "
            f"{q.opening_cash:>8.1f} {q.checkpoint_1:>8.1f} {q.checkpoint_2:>8.1f} "
            f"{q.closing_cash:>8.1f} {q.cash_change:>+8.1f}"
        )

    if result.warnings:
        print("\n[警告]")
        for w in result.warnings:
            print(f"  - {w}")


if __name__ == "__main__":
    main()
