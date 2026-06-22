"""
示例2: 程序化构建决策 - Agent辅助决策场景

适用场景：Agent 在没有决策文件时，根据策略逻辑动态生成季度操作。
"""

import sys
import os

PARENT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PARENT_DIR)

from cashflow_skill import (
    calculate_cashflow, RuleImporter, QuarterDecisionBuilder
)

# 1. 加载规则（支持 .docx / .xlsx / .json）
rules = RuleImporter.from_docx(os.path.join(PARENT_DIR, '规则_决策.docx'))
print(f"规则: {rules.competition_name}, 初始{rules.initial_cash}W")

# 2. 流式构建季度决策
decisions = [
    (QuarterDecisionBuilder(year=1, quarter=1)
     .short_loan(new=29)              # 申请29W短贷
     .expenses(rnd=40, management=10) # 研发40W + 管理费10W
     .build()),

    (QuarterDecisionBuilder(year=1, quarter=2)
     .short_loan(new=49)              # 申请49W短贷
     .material(cost=63)               # 原料63W
     .factory(rent=75)                # 租厂房75W
     .production_line(buy=432)        # 买产线432W
     .production(processing=18)       # 加工费18W
     .expenses(management=10)
     .build()),
]

# 3. 计算（不传rules参数则使用None默认，本例明确传入）
result = calculate_cashflow(
    rules=rules,
    decisions=decisions,
    output_format='text',
)

print(result)
