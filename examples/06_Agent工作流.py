"""
示例6: Agent 工作流 - 从订单到决策的完整链路

适用场景：Agent 接收订单信息，辅助生成决策，计算并展示结果。
"""

import sys
import os

PARENT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PARENT_DIR)

from cashflow_skill import (
    calculate_cashflow, RuleImporter, QuarterDecisionBuilder,
)


def agent_decision_maker(year, quarter, current_cash, orders):
    """
    极简决策策略（仅示例用）：
    - 如果现金 < 100W：申请短贷 50W
    - 如果有订单：原料和加工费按订单金额的 60% 估算
    - 每季度扣管理费 10W
    """
    d = QuarterDecisionBuilder(year=year, quarter=quarter)

    # 短贷策略
    if current_cash < 100:
        d.short_loan(new=50)
    elif current_cash > 500:
        d.short_loan(repay=30)  # 还30W

    # 订单相关支出
    order_total = sum(o.get('amount', 0) for o in orders)
    if order_total > 0:
        d.material(cost=order_total * 0.4)
        d.production(processing=order_total * 0.2)

    # 固定费用
    d.expenses(management=10)

    return d.build()


# 模拟订单
year1_orders = {
    1: [],                                          # Y1Q1无订单
    2: [{'amount': 200}, {'amount': 100}],           # Y1Q2
    3: [{'amount': 150}],                            # Y1Q3
    4: [{'amount': 300}, {'amount': 50}],            # Y1Q4
}

# 加载规则
rules = RuleImporter.from_docx(os.path.join(PARENT_DIR, '规则_决策.docx'))

# Agent 逐季度生成决策
decisions = []
current_cash = rules.initial_cash
for q in range(1, 5):
    d = agent_decision_maker(1, q, current_cash, year1_orders[q])
    decisions.append(d)
    # 简单模拟现金流变化（实际由引擎计算）
    current_cash -= 50  # 粗略估算

# 计算
result = calculate_cashflow(rules=rules, decisions=decisions, output_format='text')
print(result)
