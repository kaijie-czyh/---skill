"""现金流计算Skill - Agent系统集成模块

包结构：
- rules.py: 比赛规则定义和导入
- decision.py: 季度决策数据模型
- engine.py: 现金流计算引擎
- skill_runner.py: 统一调用入口
"""

from .rules import (
    CompetitionRules,
    LoanParams,
    FactoryInfo,
    LineInfo,
    MarketInfo,
    ISOInfo,
    MaterialInfo,
    ProductInfo,
    RuleImporter,
    RuleManager,
)
from .decision import (
    QuarterDecision,
    QuarterDecisionBuilder,
    parse_decision_file,
    parse_decisions_from_dict,
    parse_decision_json,
    parse_decision_json_string,
    parse_decision_json_data,
    parse_decision_markdown,
    parse_decision_markdown_string,
)
from .engine import (
    CashflowEngine,
    CashflowResult,
    QuarterResult,
    CashStep,
)
from .skill_runner import (
    calculate_cashflow,
    register_rules,
    load_rules_from_file,
    load_rules_from_directory,
    list_available_rules,
    set_current_rules,
)

__version__ = "1.2.0"
__all__ = [
    "CompetitionRules",
    "LoanParams",
    "FactoryInfo",
    "LineInfo",
    "MarketInfo",
    "ISOInfo",
    "MaterialInfo",
    "ProductInfo",
    "RuleImporter",
    "RuleManager",
    "QuarterDecision",
    "QuarterDecisionBuilder",
    "parse_decision_file",
    "parse_decisions_from_dict",
    "parse_decision_json",
    "parse_decision_json_string",
    "parse_decision_json_data",
    "parse_decision_markdown",
    "parse_decision_markdown_string",
    "CashflowEngine",
    "CashflowResult",
    "QuarterResult",
    "CashStep",
    "calculate_cashflow",
    "register_rules",
    "load_rules_from_file",
    "load_rules_from_directory",
    "list_available_rules",
    "set_current_rules",
]
