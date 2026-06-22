"""
示例4: 输出格式选择 - result / dict / text / markdown

适用场景：根据下游消费者（GUI/JSON/终端/报告）选择输出格式。
"""

import sys
import os

PARENT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PARENT_DIR)

from cashflow_skill import (
    calculate_cashflow, RuleImporter, QuarterDecisionBuilder,
)

rules = RuleImporter.from_docx(os.path.join(PARENT_DIR, '规则_决策.docx'))
d = (QuarterDecisionBuilder(year=1, quarter=1)
     .short_loan(new=29)
     .expenses(rnd=40, management=10)
     .expected(opening=710.0, closing=689.0)
     .build())

# 对象（默认） - 用于程序化处理
obj = calculate_cashflow(rules=rules, decisions=[d])
print(f"对象: final_cash={obj.final_cash}")

# 字典 - 用于 JSON 序列化
d_out = calculate_cashflow(rules=rules, decisions=[d], output_format='dict')
import json
print(f"字典: {json.dumps(d_out, ensure_ascii=False)[:200]}...")

# 文本 - 用于终端输出
text_out = calculate_cashflow(rules=rules, decisions=[d], output_format='text')
print(f"文本: {len(text_out)}字符, 含'现金流计算结果'={('现金流计算结果' in text_out)}")

# Markdown - 用于报告生成
md_out = calculate_cashflow(rules=rules, decisions=[d], output_format='markdown')
print(f"MD: {len(md_out)}字符, 含'# '={(('# ' in md_out) and ('现金流' in md_out))}")

# 对象本身也提供 to_* 方法
print(f"\n直接调用方法:")
print(f"  obj.to_text()   = {len(obj.to_text())}字符")
print(f"  obj.to_markdown() = {len(obj.to_markdown())}字符")
print(f"  obj.to_dict()   = {len(obj.to_dict())}顶层字段")
