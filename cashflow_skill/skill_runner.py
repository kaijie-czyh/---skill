"""
现金流计算Skill - 统一调用入口

Agent调用方式：
    from cashflow_skill import calculate_cashflow

    # 方式1: 从决策文件计算
    result = calculate_cashflow(
        rules="standard_710",
        decisions="path/to/decision.xlsx",
    )

    # 方式2: 程序化构建决策
    from cashflow_skill import QuarterDecisionBuilder
    d = (QuarterDecisionBuilder(1, 1)
         .short_loan(new=29)
         .expenses(rnd=40, management=10)
         .build())
    result = calculate_cashflow(
        rules="standard_710",
        decisions=[d],
    )

    # 方式3: 传入规则对象
    from cashflow_skill import CompetitionRules
    rules = CompetitionRules.create_710()
    result = calculate_cashflow(rules=rules, decisions="path/to/decision.xlsx")

输出格式：
    result.to_dict()      → 字典（适合程序处理）
    result.to_text()      → 纯文本（适合终端显示）
    result.to_markdown()  → Markdown（适合报告生成）
"""

from typing import Union, List, Dict, Optional
from .rules import CompetitionRules, RuleImporter, RuleManager
from .decision import (
    QuarterDecision, QuarterDecisionBuilder,
    parse_decision_file, parse_decisions_from_dict,
    parse_decision_json, parse_decision_json_string, parse_decision_json_data,
)
from .engine import CashflowEngine, CashflowResult, QuarterResult

_rule_manager = RuleManager()


def _ensure_rules(rules: Union[str, CompetitionRules, None]) -> CompetitionRules:
    if rules is None:
        r = _rule_manager.current()
        if r is None:
            return CompetitionRules.create_standard()
        return r
    if isinstance(rules, CompetitionRules):
        return rules
    if isinstance(rules, str):
        r = _rule_manager.get(rules)
        if r is not None:
            return r
        s = rules.strip()
        # JSON字符串检测（以{开头）
        if s.startswith('{'):
            return RuleImporter.from_json_string(s)
        # Markdown字符串检测（包含```json标记）
        if '```' in s:
            return RuleImporter.from_markdown_string(s)
        # 文件路径
        if rules.endswith(('.docx', '.xls', '.xlsx', '.json', '.md')):
            r = RuleImporter.from_file(rules)
            _rule_manager.register(r)
            return r
        raise ValueError(f"未找到规则配置: {rules}")
    raise TypeError(f"rules参数类型错误: {type(rules)}")


def _ensure_decisions(decisions: Union[str, List[QuarterDecision], Dict[int, QuarterDecision], None]
                       ) -> Dict[int, QuarterDecision]:
    if decisions is None:
        raise ValueError("必须提供决策数据")
    if isinstance(decisions, str):
        from .decision import parse_decision_markdown_string
        s = decisions.strip()
        # JSON字符串检测
        if s.startswith('{') or s.startswith('['):
            return parse_decision_json_string(s)
        # Markdown字符串检测（包含```json标记）
        if '```' in s:
            return parse_decision_markdown_string(s)
        # JSON文件
        if decisions.endswith('.json'):
            return parse_decision_json(decisions)
        # Markdown文件
        if decisions.endswith('.md'):
            from .decision import parse_decision_markdown
            return parse_decision_markdown(decisions)
        # Excel文件（默认）
        return parse_decision_file(decisions)
    if isinstance(decisions, list):
        return parse_decisions_from_dict(
            [d.to_dict() if isinstance(d, QuarterDecision) else d for d in decisions]
        )
    if isinstance(decisions, dict):
        return decisions
    raise TypeError(f"decisions参数类型错误: {type(decisions)}")


def calculate_cashflow(
    rules: Union[str, CompetitionRules, None] = None,
    decisions: Union[str, List[QuarterDecision], Dict[int, QuarterDecision], None] = None,
    initial_cash: Optional[float] = None,
    use_expected_opening: bool = True,
    output_format: str = "result",
) -> Union[CashflowResult, str, Dict]:
    """
    现金流计算主入口

    Args:
        rules: 比赛规则来源
            - str: 规则ID（需先注册）或规则文件路径
            - CompetitionRules: 直接传入规则对象
            - None: 使用当前默认规则
        decisions: 决策数据来源
            - str: 决策Excel文件路径
            - List[QuarterDecision]: 决策列表
            - Dict[int, QuarterDecision]: 决策字典
        initial_cash: 覆盖规则中的初始资本（可选）
        use_expected_opening: 是否使用决策文件中的期初现金（验证模式）
        output_format: 输出格式
            - "result": 返回CashflowResult对象
            - "dict": 返回字典
            - "text": 返回纯文本
            - "markdown": 返回Markdown

    Returns:
        根据output_format返回对应格式
    """
    r = _ensure_rules(rules)
    if initial_cash is not None:
        r.initial_cash = initial_cash

    d = _ensure_decisions(decisions)

    engine = CashflowEngine(r)
    result = engine.run(d, use_expected_opening=use_expected_opening)

    if output_format == "dict":
        return result.to_dict()
    elif output_format == "text":
        return result.to_text()
    elif output_format == "markdown":
        return result.to_markdown()
    else:
        return result


def register_rules(rules: CompetitionRules):
    _rule_manager.register(rules)


def load_rules_from_file(file_path: str, session_id: Optional[str] = None) -> CompetitionRules:
    rules = RuleImporter.from_file(file_path)
    if session_id:
        rules.session_id = session_id
    _rule_manager.register(rules)
    return rules


def load_rules_from_directory(dir_path: str):
    _rule_manager.load_directory(dir_path)


def list_available_rules() -> List[str]:
    return _rule_manager.list_sessions()


def set_current_rules(session_id: str) -> bool:
    return _rule_manager.set_current(session_id)
