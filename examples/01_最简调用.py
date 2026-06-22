"""
示例1: 最简调用 - 从规则DOCX和决策Excel计算5年现金流

适用场景：用户已经准备好规则文件和决策文件，只需要快速得出结果。
"""

import sys
import os

# 路径配置 - 包所在目录的父目录加入搜索路径
SKILL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cashflow_skill')
PARENT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PARENT_DIR)

from cashflow_skill import calculate_cashflow

# 文件路径
RULES = os.path.join(PARENT_DIR, '规则_决策.docx')
DECISIONS = os.path.join(PARENT_DIR, '决策_测试.xlsx')

# 一行调用
result = calculate_cashflow(
    rules=RULES,           # 规则文件路径（自动识别 .docx 后缀）
    decisions=DECISIONS,   # 决策文件路径（自动识别 .xlsx 后缀）
    output_format='markdown',  # 返回Markdown格式字符串
)

# 打印结果
print(result)

# 也可以用对象方式获取结构化数据
obj = calculate_cashflow(rules=RULES, decisions=DECISIONS)
print(f"\n初始资本: {obj.initial_cash}W")
print(f"最终现金: {obj.final_cash}W")
print(f"季度数: {len(obj.quarters)}")
