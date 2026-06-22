"""
示例5: 验证模式 vs 独立计算模式

use_expected_opening=True  →  验证模式: 用决策文件中的期初现金，引擎状态由其控制
                              适用于对比Excel预期值、调试

use_expected_opening=False →  独立计算模式: 引擎自主计算，不参考决策中的预期值
                              适用于Agent纯生成决策场景

⚠️  本示例中的差异是**预期现象**，因为决策_结果验证.xlsx的预期值是手动硬编码的，
    与引擎连续计算会有偏差。验证模式适合对比 Excel 手动预期值；
    独立计算模式适合无预期值的Agent生成场景。
"""

import sys
import os

PARENT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PARENT_DIR)

from cashflow_skill import calculate_cashflow, RuleImporter

rules = RuleImporter.from_docx(os.path.join(PARENT_DIR, '规则_决策.docx'))
DECISIONS = os.path.join(PARENT_DIR, '决策_结果验证.xlsx')

# 验证模式：若决策文件提供期初现金，使用它
r_verify = calculate_cashflow(
    rules=rules, decisions=DECISIONS, use_expected_opening=True
)

# 独立计算：完全由引擎从前一季度期末推到下一季度
r_indep = calculate_cashflow(
    rules=rules, decisions=DECISIONS, use_expected_opening=False
)

# 对比
print(f"{'季度':<8} {'验证模式期初':<14} {'独立计算期初':<14} {'差异'}")
for i, (qv, qi) in enumerate(zip(r_verify.quarters, r_indep.quarters)):
    diff = qv.opening_cash - qi.opening_cash
    yr = i // 4 + 1
    qtr = i % 4 + 1
    flag = ' ⚠️ 差异' if abs(diff) > 0.5 else ''
    print(f"Y{yr}Q{qtr:<5} {qv.opening_cash:<14.1f} {qi.opening_cash:<14.1f} {diff:+.1f}{flag}")
