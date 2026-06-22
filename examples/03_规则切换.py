"""
示例3: 规则切换 - 多场次比赛支持

适用场景：不同场次使用不同初始资本/利率/价格参数，
需要一次性注册多个规则并按需切换。
"""

import sys
import os

PARENT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PARENT_DIR)

from cashflow_skill import (
    calculate_cashflow, CompetitionRules,
    QuarterDecisionBuilder,
    register_rules, list_available_rules, set_current_rules,
)

# 1. 注册多个规则场次
register_rules(CompetitionRules(
    competition_name="A场(600W)",
    session_id="session_a",
    initial_cash=600.0,
))
register_rules(CompetitionRules(
    competition_name="B场(800W)",
    session_id="session_b",
    initial_cash=800.0,
))
print(f"已注册规则: {list_available_rules()}")

# 2. 准备一份共享决策
d = (QuarterDecisionBuilder(year=1, quarter=1)
     .short_loan(new=29)
     .expenses(rnd=40, management=10)
     .build())

# 3. 切换到不同规则计算
for sid in ['session_a', 'session_b']:
    assert set_current_rules(sid), f"切换到{sid}失败"
    result = calculate_cashflow(decisions=[d])
    print(f"  [{sid}] 初始={result.initial_cash}W → 期末={result.quarters[0].closing_cash:.0f}W")
