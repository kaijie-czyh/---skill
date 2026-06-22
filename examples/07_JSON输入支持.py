"""
示例7: JSON/Markdown 输入支持（Agent系统常用）

在Agent系统中，规则和决策可能已经处理为JSON或Markdown格式。
本示例展示：
1. JSON字符串直接传入规则/决策
2. JSON文件传入
3. 多种JSON格式（字典/列表/嵌套/简化）
4. 百分比字符串自动归一化（"10%" → 0.10）
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from cashflow_skill import calculate_cashflow, RuleImporter, parse_decision_json_string


print('=' * 60)
print('示例7: JSON/Markdown 输入支持')
print('=' * 60)
print()

# 1. JSON字符串传入规则
print('【1】规则: JSON字符串（标准格式）')
rules_json = '''
{
  "initial_cash": 710,
  "management_fee": 10,
  "loan": {
    "long_term_rate": 0.10,
    "short_term_rate": 0.05,
    "discount_rate_12": 0.10,
    "discount_rate_34": 0.125
  }
}
'''
r1 = RuleImporter.from_json_string(rules_json)
print(f'  比赛={r1.competition_name}, 初始={r1.initial_cash}W, 长贷={r1.loan.long_term_rate*100}%')
print()

# 2. 简化格式（Agent系统中常因简洁而采用）
print('【2】规则: 简化格式（initial_capital + 扁平贷款）')
simple_json = '{"initial_capital": 600, "long_term_rate": 0.10, "short_term_rate": 0.05}'
r2 = RuleImporter.from_json_string(simple_json)
print(f'  初始={r2.initial_cash}W, 长贷={r2.loan.long_term_rate*100}%')
print()

# 3. 百分比字符串自动归一化
print('【3】规则: 百分比字符串（"10%"自动转为0.10）')
pct_json = '{"initial_cash": 600, "loan": {"long_term_rate": "10%", "short_term_rate": "5%", "discount_rate_12": "12%"}}'
r3 = RuleImporter.from_json_string(pct_json)
print(f'  长贷={r3.loan.long_term_rate*100}%, 短贷={r3.loan.short_term_rate*100}%, 贴现12q={r3.loan.discount_rate_12*100}%')
print()

# 4. 决策: 字典格式（季度编号为key）
print('【4】决策: 字典格式 (key=季度编号)')
decision_dict = '''
{
  "1": {"year": 1, "quarter": 1, "new_short_loan": 29, "management_fee": 10},
  "2": {"year": 1, "quarter": 2, "new_short_loan": 49, "material_cost": 63, "management_fee": 10},
  "3": {"year": 1, "quarter": 3, "new_short_loan": 0, "management_fee": 10, "repay_short_loan": 0}
}
'''
decisions = parse_decision_json_string(decision_dict)
print(f'  解析季度数={len(decisions)}, Y1Q1短贷={decisions[1].new_short_loan}W, Y1Q2原料={decisions[2].material_cost}W')
print()

# 5. 决策: 列表格式
print('【5】决策: 列表格式（按顺序）')
decision_list = '''
[
  {"year": 1, "quarter": 1, "new_short_loan": 29, "management_fee": 10},
  {"year": 1, "quarter": 2, "new_short_loan": 49, "material_cost": 63, "management_fee": 10}
]
'''
decisions2 = parse_decision_json_string(decision_list)
print(f'  解析季度数={len(decisions2)}')
print()

# 6. 一行调用: calculate_cashflow 接受JSON字符串
print('【6】一行调用: JSON规则 + JSON决策')
result = calculate_cashflow(
    rules='{"initial_cash": 710, "loan": {"long_term_rate": 0.10, "short_term_rate": 0.05}}',
    decisions='{"1": {"new_short_loan": 29, "management_fee": 10}}',
    output_format='text',
)
print(result)
print()

# 7. 完整规则（包含厂房、产品）
print('【7】完整规则JSON（含factories/products/bom）')
complex_json = '''
{
  "initial_cash": 600,
  "management_fee": 10,
  "loan": {"long_term_rate": 0.10, "short_term_rate": 0.05},
  "factories": [
    {"name": "大厂房", "buy_price": 1000, "rent_price": 100, "capacity": 9}
  ],
  "products": [
    {"name": "P1", "processing_fee": 1, "direct_cost": 1, "bom": {"R1": 1, "R2": 1}}
  ],
  "materials": [
    {"name": "R1", "unit_price": 1, "lead_time": 1},
    {"name": "R2", "unit_price": 1, "lead_time": 1}
  ]
}
'''
r_full = RuleImporter.from_json_string(complex_json)
print(f'  厂房: {list(r_full.factories.keys())}')
print(f'  产品: {list(r_full.products.keys())}, P1 BOM: {r_full.products["P1"].bom}')
print(f'  原料: {list(r_full.materials.keys())}')
print()

# 8. 嵌套格式
print('【8】决策: 嵌套格式 {"quarters": [...]}')
nested_json = '''
{
  "competition": "ERP2026",
  "session_id": "s01",
  "quarters": [
    {"year": 1, "quarter": 1, "new_short_loan": 29, "management_fee": 10}
  ]
}
'''
decisions3 = parse_decision_json_string(nested_json)
print(f'  解析季度数={len(decisions3)}')
print()

print('=' * 60)
print('关键点总结：')
print('=' * 60)
print('  - rules 支持: 文件路径 / 规则对象 / JSON字符串 / JSON文件 / 已注册ID')
print('  - decisions 支持: Excel文件 / JSON文件 / JSON字符串 / 字典 / 列表')
print('  - JSON规则支持两种格式: 嵌套({"loan":{...}}) + 简化(扁平)')
print('  - 百分比字段支持多种表示: "10%" / 10 / 0.10 均自动归一')
print('  - 决策JSON支持三种结构: 字典(编号key) / 列表 / 嵌套({"quarters":...})')
print('  - calculate_cashflow 一行调用，自动识别类型')
