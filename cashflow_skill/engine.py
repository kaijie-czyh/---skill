"""
现金流计算引擎

核心逻辑（基于v5验证版）：
- 期初现金已包含年初操作（贴现/广告费/长贷利息等），不重复处理
- 操作顺序：短贷→贴现→原料→厂房/产线→应收→交货→费用
- 应收账款使用决策文件值，不自行滚动
- 贴现处理：面值入账 + 贴息单独扣除
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
from .rules import CompetitionRules
from .decision import QuarterDecision


@dataclass
class CashStep:
    name: str
    amount: float
    is_inflow: bool
    cash_after: float


@dataclass
class QuarterResult:
    year: int = 0
    quarter: int = 0
    opening_cash: float = 0.0
    closing_cash: float = 0.0
    cash_change: float = 0.0
    checkpoint_1: float = 0.0
    checkpoint_2: float = 0.0
    steps: List[CashStep] = field(default_factory=list)
    inflows: Dict[str, float] = field(default_factory=dict)
    outflows: Dict[str, float] = field(default_factory=dict)
    total_inflow: float = 0.0
    total_outflow: float = 0.0
    short_loan_balance: float = 0.0
    long_loan_balance: float = 0.0
    warnings: List[str] = field(default_factory=list)
    expected_opening_cash: Optional[float] = None
    expected_checkpoint_1: Optional[float] = None
    expected_checkpoint_2: Optional[float] = None
    expected_closing_cash: Optional[float] = None

    def label(self) -> str:
        return f"Y{self.year}Q{self.quarter}"


@dataclass
class CashflowResult:
    initial_cash: float = 0.0
    final_cash: float = 0.0
    quarters: List[QuarterResult] = field(default_factory=list)
    rules_summary: str = ""
    warnings: List[str] = field(default_factory=list)

    def get_quarter(self, year: int, quarter: int) -> Optional[QuarterResult]:
        for q in self.quarters:
            if q.year == year and q.quarter == quarter:
                return q
        return None

    def to_text(self) -> str:
        lines = []
        lines.append("=" * 70)
        lines.append("现金流计算结果")
        lines.append("=" * 70)
        if self.rules_summary:
            lines.append(self.rules_summary)
        lines.append(f"初始资本: {self.initial_cash:.1f}W → 最终现金: {self.final_cash:.1f}W")
        lines.append("")

        for q in self.quarters:
            lines.append(f"--- {q.label()} ---")
            lines.append(f"  期初: {q.opening_cash:.1f}W → 期末: {q.closing_cash:.1f}W "
                         f"(变化: {q.cash_change:+.1f}W)")
            for s in q.steps:
                sign = "+" if s.is_inflow else "-"
                lines.append(f"    {sign}{s.name}: {s.amount:.1f}W → {s.cash_after:.1f}W")
            if q.warnings:
                for w in q.warnings:
                    lines.append(f"    ⚠ {w}")
            lines.append("")

        if self.warnings:
            lines.append("全局警告:")
            for w in self.warnings:
                lines.append(f"  ⚠ {w}")

        return "\n".join(lines)

    def to_markdown(self) -> str:
        lines = ["# 现金流计算结果", ""]
        if self.rules_summary:
            lines.append(f"**规则**: {self.rules_summary}")
        lines.append(f"**初始资本**: {self.initial_cash:.1f}W | **最终现金**: {self.final_cash:.1f}W")
        lines.append("")

        lines.append("## 逐季度汇总")
        lines.append("")
        lines.append("| 季度 | 期初 | ck1 | ck2 | 期末 | 变化 |")
        lines.append("|------|------|-----|-----|------|------|")
        for q in self.quarters:
            lines.append(f"| {q.label()} | {q.opening_cash:.1f} | {q.checkpoint_1:.1f} | "
                         f"{q.checkpoint_2:.1f} | {q.closing_cash:.1f} | {q.cash_change:+.1f} |")

        lines.append("")
        lines.append("## 逐季度明细")
        lines.append("")
        for q in self.quarters:
            lines.append(f"### {q.label()} (期初{q.opening_cash:.1f}W → 期末{q.closing_cash:.1f}W)")
            lines.append("")
            if q.steps:
                lines.append("| 方向 | 项目 | 金额 | 余额 |")
                lines.append("|------|------|------|------|")
                for s in q.steps:
                    d = "收入" if s.is_inflow else "支出"
                    lines.append(f"| {d} | {s.name} | {s.amount:.1f}W | {s.cash_after:.1f}W |")
            if q.warnings:
                for w in q.warnings:
                    lines.append(f"> ⚠ {w}")
            lines.append("")

        return "\n".join(lines)

    def to_dict(self) -> Dict:
        import dataclasses
        return dataclasses.asdict(self)


class CashflowEngine:
    """
    现金流计算引擎

    使用方式：
        engine = CashflowEngine(rules)
        result = engine.run(decisions)

    或逐季度执行：
        engine = CashflowEngine(rules)
        for d in decisions:
            qr = engine.execute_quarter(d)
    """

    def __init__(self, rules: CompetitionRules):
        self.rules = rules
        self.cash = rules.initial_cash
        self.short_loan = 0.0
        self.long_loan = 0.0
        self._results: List[QuarterResult] = []

    def reset(self):
        self.cash = self.rules.initial_cash
        self.short_loan = 0.0
        self.long_loan = 0.0
        self._results = []

    def execute_quarter(self, d: QuarterDecision, use_expected_opening: bool = True) -> QuarterResult:
        """
        执行单个季度的现金流计算

        Args:
            d: 季度决策数据
            use_expected_opening: 是否使用决策文件中的期初现金（验证模式），
                                  False则使用引擎连续计算值

        Returns:
            QuarterResult: 季度现金流结果
        """
        # 只有当expected_opening_cash为有效正值时才覆盖（0表示未提供，应使用连续计算值）
        if use_expected_opening and d.expected_opening_cash:
            self.cash = d.expected_opening_cash

        result = QuarterResult(
            year=d.year,
            quarter=d.quarter,
            opening_cash=self.cash,
            expected_opening_cash=d.expected_opening_cash,
            expected_checkpoint_1=d.expected_checkpoint_1,
            expected_checkpoint_2=d.expected_checkpoint_2,
            expected_closing_cash=d.expected_closing_cash,
        )

        def step(name: str, amount: float, is_inflow: bool = False):
            if abs(amount) < 0.01:
                return
            if is_inflow:
                self.cash += amount
                result.inflows[name] = amount
            else:
                self.cash -= amount
                result.outflows[name] = amount
            result.steps.append(CashStep(
                name=name, amount=amount,
                is_inflow=is_inflow, cash_after=self.cash,
            ))

        step('短贷还款', d.repay_short_loan)
        self.short_loan -= d.repay_short_loan

        # 短贷利 = 短贷还款 × 5%（ERP沙盘规则：按本季还款额计息）
        short_loan_interest_calc = round(d.repay_short_loan * 0.05)
        step('短贷利息', short_loan_interest_calc)

        step('申请短贷', d.new_short_loan, is_inflow=True)
        self.short_loan += d.new_short_loan

        # 贴现：Excel决策文件中"贴现 12q/34q/利息"有两个区域
        # row 4-7(季初贴现区)和row 19-22(运营贴现区)，
        # 同一季度只会有一处填值，将两区相加避免漏算
        step('贴现12q(面值)', d.top_discount_12 + d.bottom_discount_12, is_inflow=True)
        step('贴现34q(面值)', d.top_discount_34 + d.bottom_discount_34, is_inflow=True)
        step('贴现利息', d.top_discount_interest + d.bottom_discount_interest)

        step('更新原料', d.material_cost)

        # 年初操作（这些发生在ck1之前）
        step('长贷利息', d.long_loan_interest)
        step('长贷还款', d.long_loan_repay)
        step('申请长贷', d.new_long_loan, is_inflow=True)
        self.long_loan += d.new_long_loan
        step('广告费', d.ad_fee)
        step('信息费', d.info_fee)
        step('税金', d.tax)

        result.checkpoint_1 = self.cash

        step('厂房租赁', d.factory_rent)
        step('厂房购买', d.factory_buy)
        step('生产线购买', d.line_buy)
        step('生产线变卖', d.line_sell, is_inflow=True)
        step('生产线转产', d.line_change)
        step('紧急采购原料', d.emergency_purchase_raw)
        step('加工费', d.processing_cost)

        result.checkpoint_2 = self.cash

        step('应收账款更新', d.receivables_collected, is_inflow=True)
        step('紧急采购产品', d.emergency_purchase_product)
        step('按订单交货(0q)', d.order_delivery_0q, is_inflow=True)
        step('出售库存', d.sell_inventory, is_inflow=True)
        step('厂房贴现', d.factory_discount, is_inflow=True)
        step('厂房租转买', d.factory_rent_to_buy)
        step('厂房买转租', d.factory_buy_to_rent, is_inflow=True)
        step('产品研发', d.product_rnd)
        step('ISO认证', d.iso_fee)
        step('市场开拓', d.market_dev)
        # 注意：折旧费(d.depreciation)和产线维护费(d.line_maintenance_fee)由rules规则引擎另行处理，本期现金流不扣除
        step('维护费', d.maintenance_fee)
        step('厂房续租', d.factory_renew_rent)
        step('违约金', d.penalty)
        step('管理费', d.management_fee)

        result.closing_cash = self.cash
        result.cash_change = result.closing_cash - result.opening_cash
        result.total_inflow = sum(result.inflows.values())
        result.total_outflow = sum(result.outflows.values())
        result.short_loan_balance = self.short_loan
        result.long_loan_balance = self.long_loan

        if self.cash < 0:
            result.warnings.append(f"现金为负: {self.cash:.1f}W，可能破产！")

        self._results.append(result)
        return result

    def run(self, decisions: Dict[int, QuarterDecision],
            use_expected_opening: bool = True) -> CashflowResult:
        """
        执行多年期现金流模拟

        Args:
            decisions: 季度决策字典 {q_num: QuarterDecision}
            use_expected_opening: 验证模式用True，独立计算用False

        Returns:
            CashflowResult: 完整现金流结果
        """
        self.reset()
        all_warnings = []

        for q_num in sorted(decisions.keys()):
            d = decisions[q_num]
            qr = self.execute_quarter(d, use_expected_opening=use_expected_opening)
            if qr.warnings:
                all_warnings.extend([f"{qr.label()}: {w}" for w in qr.warnings])

        result = CashflowResult(
            initial_cash=self.rules.initial_cash,
            final_cash=self.cash,
            quarters=list(self._results),
            rules_summary=self.rules.summary(),
            warnings=all_warnings,
        )
        return result

    def run_single(self, d: QuarterDecision,
                   current_cash: Optional[float] = None,
                   short_loan_balance: float = 0.0,
                   long_loan_balance: float = 0.0) -> QuarterResult:
        """
        独立计算单个季度（不依赖引擎状态）

        Args:
            d: 季度决策
            current_cash: 当前现金（None则用规则初始值）
            short_loan_balance: 短贷余额
            long_loan_balance: 长贷余额

        Returns:
            QuarterResult
        """
        self.cash = current_cash if current_cash is not None else self.rules.initial_cash
        self.short_loan = short_loan_balance
        self.long_loan = long_loan_balance
        self._results = []
        return self.execute_quarter(d, use_expected_opening=False)
