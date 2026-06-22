"""
cashflow-skill 端到端验证脚本

验证内容：
1. 包导入正常
2. 规则配置（内置+从DOCX导入）
3. 程序化构建决策并计算
4. 从Excel决策文件计算5年现金流
5. 多种输出格式
6. 规则管理（多场次切换）
7. 与Excel预期值对比

运行：python test_skill.py
"""

import sys
import os

SKILL_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(SKILL_DIR)
sys.path.insert(0, PARENT_DIR)

from cashflow_skill import (
    calculate_cashflow,
    CompetitionRules,
    RuleImporter,
    QuarterDecision,
    QuarterDecisionBuilder,
    parse_decision_file,
    register_rules,
    list_available_rules,
    set_current_rules,
)

RULES_DOCX = os.path.join(PARENT_DIR, '规则_决策.docx')
DECISION_XLSX = os.path.join(PARENT_DIR, '决策_测试.xlsx')
VERIFY_XLSX = os.path.join(PARENT_DIR, '决策_结果验证.xlsx')


def test_1_import():
    """测试1: 基础导入"""
    print("\n" + "=" * 60)
    print("测试1: 基础导入")
    print("=" * 60)

    from cashflow_skill import (
        CompetitionRules, CashflowEngine, QuarterDecision,
        QuarterDecisionBuilder, RuleImporter, RuleManager,
        parse_decision_file, calculate_cashflow,
    )
    print("✓ 所有核心类导入成功")
    return True


def test_2_rules():
    """测试2: 规则配置 - 内置和DOCX导入"""
    print("\n" + "=" * 60)
    print("测试2: 规则配置")
    print("=" * 60)

    # 内置规则
    rules_std = CompetitionRules.create_standard()
    assert rules_std.initial_cash == 600.0
    print(f"  内置标准规则: 初始{rules_std.initial_cash}W, 长贷{rules_std.loan.long_term_rate*100}%")

    rules_710 = CompetitionRules.create_710()
    assert rules_710.initial_cash == 710.0
    print(f"  内置710规则: 初始{rules_710.initial_cash}W, 长贷{rules_710.loan.long_term_rate*100}%")

    # DOCX导入
    if os.path.exists(RULES_DOCX):
        rules_docx = RuleImporter.from_docx(RULES_DOCX)
        assert rules_docx.initial_cash == 710.0, f"期望710W, 实际{rules_docx.initial_cash}W"
        print(f"  DOCX导入规则: 初始{rules_docx.initial_cash}W, 管理费{rules_docx.management_fee}W")
        print(f"  规则摘要: {rules_docx.summary().split(chr(10))[0]}")
        print("✓ 规则配置正确")
        return True
    else:
        print(f"  ⚠ DOCX文件不存在: {RULES_DOCX}")
        return False


def test_3_programmatic():
    """测试3: 程序化构建决策并计算"""
    print("\n" + "=" * 60)
    print("测试3: 程序化构建决策")
    print("=" * 60)

    rules = CompetitionRules.create_710()

    d1 = (QuarterDecisionBuilder(year=1, quarter=1)
          .short_loan(new=29)
          .expenses(rnd=40, management=10)
          .expected(opening=710.0, closing=689.0)
          .build())

    d2 = (QuarterDecisionBuilder(year=1, quarter=2)
          .short_loan(new=49)
          .material(cost=63)
          .factory(rent=75)
          .production_line(buy=432)
          .production(processing=18)
          .expenses(management=10)
          .expected(opening=689.0, closing=140.0)
          .build())

    result = calculate_cashflow(
        rules=rules,
        decisions=[d1, d2],
        use_expected_opening=True,
    )

    print(f"  初始: {result.initial_cash}W → 最终: {result.final_cash}W")
    print(f"  季度数: {len(result.quarters)}")
    for q in result.quarters:
        print(f"    {q.label()}: {q.opening_cash:.0f}W → {q.closing_cash:.0f}W")

    assert abs(result.quarters[0].closing_cash - 689.0) < 0.1, f"Y1Q1失败: {result.quarters[0].closing_cash}"
    assert abs(result.quarters[1].closing_cash - 140.0) < 0.1, f"Y1Q2失败: {result.quarters[1].closing_cash}"
    print("✓ Y1Q1=689W, Y1Q2=140W 完全匹配")
    return True


def test_4_excel_file():
    """测试4: 从Excel决策文件计算5年现金流"""
    print("\n" + "=" * 60)
    print("测试4: 5年完整Excel决策计算")
    print("=" * 60)

    if not os.path.exists(DECISION_XLSX):
        print(f"  ✗ 决策文件不存在: {DECISION_XLSX}")
        return False

    decisions = parse_decision_file(DECISION_XLSX)
    print(f"  解析季度数: {len(decisions)}")

    result = calculate_cashflow(
        rules=RULES_DOCX,
        decisions=DECISION_XLSX,
        use_expected_opening=True,
    )

    print(f"  初始: {result.initial_cash}W → 最终: {result.final_cash}W")
    print(f"  季度数: {len(result.quarters)}")
    for q in result.quarters:
        print(f"    {q.label()}: {q.opening_cash:.0f}W → {q.closing_cash:.0f}W")

    assert len(result.quarters) == 20, f"期望20季度, 实际{len(result.quarters)}"
    print("✓ 5年20季度计算完成")
    return True


def test_5_output_formats():
    """测试5: 多种输出格式"""
    print("\n" + "=" * 60)
    print("测试5: 多种输出格式")
    print("=" * 60)

    rules = CompetitionRules.create_710()
    d = (QuarterDecisionBuilder(year=1, quarter=1)
         .short_loan(new=29)
         .expenses(rnd=40, management=10)
         .expected(opening=710.0, closing=689.0)
         .build())

    result = calculate_cashflow(rules=rules, decisions=[d])

    # dict 格式
    d_out = result.to_dict()
    print(f"  dict格式: {len(d_out)} 个顶层字段, quarters={len(d_out.get('quarters', []))}季度")
    assert 'quarters' in d_out
    assert 'final_cash' in d_out

    # text 格式
    text_out = result.to_text()
    print(f"  text格式: {len(text_out)} 字符")
    assert '现金流计算结果' in text_out
    assert '689' in text_out

    # markdown 格式
    md_out = result.to_markdown()
    print(f"  markdown格式: {len(md_out)} 字符")
    assert '# 现金流计算结果' in md_out
    assert '| 季度' in md_out

    print("✓ 所有输出格式正确")
    return True


def test_6_rule_management():
    """测试6: 规则管理 - 多场次切换"""
    print("\n" + "=" * 60)
    print("测试6: 规则管理（多场次切换）")
    print("=" * 60)

    rules_a = CompetitionRules(competition_name="规则A", session_id="rule_a",
                                initial_cash=600.0)
    rules_b = CompetitionRules(competition_name="规则B", session_id="rule_b",
                                initial_cash=800.0)

    register_rules(rules_a)
    register_rules(rules_b)

    sessions = list_available_rules()
    print(f"  已注册规则: {sessions}")
    assert 'rule_a' in sessions
    assert 'rule_b' in sessions

    # 切换到规则B并计算
    ok = set_current_rules('rule_b')
    assert ok
    d = (QuarterDecisionBuilder(year=1, quarter=1)
         .expected(opening=800.0, closing=800.0)
         .build())
    result = calculate_cashflow(decisions=[d])
    assert result.initial_cash == 800.0
    print(f"  切换规则B后: 初始={result.initial_cash}W ✓")
    print("✓ 规则管理功能正常")
    return True


def test_7_verify_against_excel():
    """测试7: 与Excel预期值对比验证"""
    print("\n" + "=" * 60)
    print("测试7: 与决策_结果验证.xlsx预期值对比")
    print("=" * 60)

    if not os.path.exists(VERIFY_XLSX):
        print(f"  ⚠ 验证文件不存在: {VERIFY_XLSX}")
        return True  # 跳过但不算失败

    import openpyxl
    wb = openpyxl.load_workbook(VERIFY_XLSX, data_only=True)
    ws = wb.active

    rules = RuleImporter.from_docx(RULES_DOCX)
    result = calculate_cashflow(
        rules=rules,
        decisions=VERIFY_XLSX,
        use_expected_opening=False,
    )

    all_ok = True
    for yr in [1, 2]:
        col = 2 if yr == 1 else 16
        for q in range(4):
            idx = (yr - 1) * 4 + q
            qr = result.quarters[idx]
            excel_ck1 = ws.cell(row=24, column=col + q).value or 0
            excel_ck2 = ws.cell(row=32, column=col + q).value or 0
            excel_close = ws.cell(row=47, column=col + q).value or 0
            max_diff = max(
                abs(qr.checkpoint_1 - excel_ck1),
                abs(qr.checkpoint_2 - excel_ck2),
                abs(qr.closing_cash - excel_close),
            )
            status = 'OK' if max_diff < 0.5 else 'DIFF'
            if status == 'DIFF':
                all_ok = False
            print(f"  Y{yr}Q{q+1}: ck1={qr.checkpoint_1:.0f} ck2={qr.checkpoint_2:.0f} 期末={qr.closing_cash:.0f} [{status}]")

    wb.close()
    if all_ok:
        print("✓ Y1-Y2 共8季度全部与Excel预期值匹配")
    else:
        print("✗ 存在偏差")
    return all_ok


def main():
    print("\n" + "=" * 70)
    print(" " * 20 + "cashflow-skill 端到端验证")
    print("=" * 70)

    tests = [
        ("基础导入", test_1_import),
        ("规则配置", test_2_rules),
        ("程序化构建", test_3_programmatic),
        ("Excel文件计算", test_4_excel_file),
        ("输出格式", test_5_output_formats),
        ("规则管理", test_6_rule_management),
        ("与Excel对比验证", test_7_verify_against_excel),
    ]

    passed = 0
    failed = 0
    for name, t in tests:
        try:
            if t():
                passed += 1
            else:
                failed += 1
                print(f"  ✗ {name} 未通过")
        except Exception as e:
            failed += 1
            print(f"  ✗ {name} 异常: {e}")
            import traceback
            traceback.print_exc()

    print("\n" + "=" * 70)
    print(f" 验证结果: {passed}/{len(tests)} 通过, {failed} 失败")
    print("=" * 70)
    return failed == 0


if __name__ == '__main__':
    ok = main()
    sys.exit(0 if ok else 1)
