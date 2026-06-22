"""
决策数据模型与解析器

支持两种输入方式：
1. 从决策文件(Excel)解析 → parse_decision_file()
2. 程序化构建 → QuarterDecision() + QuarterDecisionBuilder
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
import pandas as pd


@dataclass
class QuarterDecision:
    year: int = 1
    quarter: int = 1

    repay_short_loan: float = 0.0
    short_loan_interest: float = 0.0
    new_short_loan: float = 0.0

    bottom_discount_12: float = 0.0
    bottom_discount_34: float = 0.0
    bottom_discount_interest: float = 0.0

    material_cost: float = 0.0
    factory_rent: float = 0.0
    factory_buy: float = 0.0
    line_buy: float = 0.0
    line_sell: float = 0.0
    line_change: float = 0.0
    emergency_purchase_raw: float = 0.0
    processing_cost: float = 0.0

    receivables_collected: float = 0.0
    emergency_purchase_product: float = 0.0
    order_delivery_0q: float = 0.0
    sell_inventory: float = 0.0
    factory_discount: float = 0.0
    factory_rent_to_buy: float = 0.0
    factory_buy_to_rent: float = 0.0

    product_rnd: float = 0.0
    iso_fee: float = 0.0
    market_dev: float = 0.0
    maintenance_fee: float = 0.0
    factory_renew_rent: float = 0.0
    penalty: float = 0.0
    management_fee: float = 0.0

    top_discount_12: float = 0.0
    top_discount_34: float = 0.0
    top_discount_interest: float = 0.0
    long_loan_repay: float = 0.0
    long_loan_interest: float = 0.0
    ad_fee: float = 0.0
    info_fee: float = 0.0
    tax: float = 0.0
    new_long_loan: float = 0.0

    expected_opening_cash: Optional[float] = None
    expected_checkpoint_1: Optional[float] = None
    expected_checkpoint_2: Optional[float] = None
    expected_closing_cash: Optional[float] = None

    depreciation: float = 0.0
    line_maintenance_fee: float = 0.0

    def total_inflow(self) -> float:
        return (self.new_short_loan + self.bottom_discount_12 + self.bottom_discount_34
                + self.receivables_collected + self.order_delivery_0q
                + self.sell_inventory + self.factory_discount
                + self.factory_buy_to_rent + self.line_sell
                + self.new_long_loan)

    def total_outflow(self) -> float:
        return (self.repay_short_loan + self.short_loan_interest
                + self.bottom_discount_interest + self.material_cost
                + self.factory_rent + self.factory_buy + self.line_buy
                + self.line_change + self.emergency_purchase_raw
                + self.processing_cost + self.emergency_purchase_product
                + self.factory_rent_to_buy + self.product_rnd
                + self.iso_fee + self.market_dev + self.maintenance_fee
                + self.factory_renew_rent + self.penalty + self.management_fee
                + self.long_loan_repay + self.long_loan_interest
                + self.ad_fee + self.info_fee + self.tax)

    def net_change(self) -> float:
        return self.total_inflow() - self.total_outflow()

    def to_dict(self) -> Dict:
        import dataclasses
        return dataclasses.asdict(self)

    def label(self) -> str:
        return f"Y{self.year}Q{self.quarter}"


class QuarterDecisionBuilder:
    """流式构建季度决策"""

    def __init__(self, year: int = 1, quarter: int = 1):
        self._d = QuarterDecision(year=year, quarter=quarter)

    def short_loan(self, repay: float = 0, interest: float = 0, new: float = 0) -> 'QuarterDecisionBuilder':
        self._d.repay_short_loan = repay
        self._d.short_loan_interest = interest
        self._d.new_short_loan = new
        return self

    def discount(self, d12: float = 0, d34: float = 0, interest: float = 0) -> 'QuarterDecisionBuilder':
        self._d.bottom_discount_12 = d12
        self._d.bottom_discount_34 = d34
        self._d.bottom_discount_interest = interest
        return self

    def material(self, cost: float = 0) -> 'QuarterDecisionBuilder':
        self._d.material_cost = cost
        return self

    def factory(self, rent: float = 0, buy: float = 0, renew: float = 0,
                rent_to_buy: float = 0, buy_to_rent: float = 0,
                discount: float = 0) -> 'QuarterDecisionBuilder':
        self._d.factory_rent = rent
        self._d.factory_buy = buy
        self._d.factory_renew_rent = renew
        self._d.factory_rent_to_buy = rent_to_buy
        self._d.factory_buy_to_rent = buy_to_rent
        self._d.factory_discount = discount
        return self

    def production_line(self, buy: float = 0, sell: float = 0,
                        change: float = 0) -> 'QuarterDecisionBuilder':
        self._d.line_buy = buy
        self._d.line_sell = sell
        self._d.line_change = change
        return self

    def production(self, processing: float = 0, emergency_raw: float = 0,
                   emergency_product: float = 0) -> 'QuarterDecisionBuilder':
        self._d.processing_cost = processing
        self._d.emergency_purchase_raw = emergency_raw
        self._d.emergency_purchase_product = emergency_product
        return self

    def revenue(self, receivables: float = 0, delivery_0q: float = 0,
                sell_inventory: float = 0) -> 'QuarterDecisionBuilder':
        self._d.receivables_collected = receivables
        self._d.order_delivery_0q = delivery_0q
        self._d.sell_inventory = sell_inventory
        return self

    def expenses(self, rnd: float = 0, iso: float = 0, market: float = 0,
                 maintenance: float = 0, penalty: float = 0,
                 management: float = 0) -> 'QuarterDecisionBuilder':
        self._d.product_rnd = rnd
        self._d.iso_fee = iso
        self._d.market_dev = market
        self._d.maintenance_fee = maintenance
        self._d.penalty = penalty
        self._d.management_fee = management
        return self

    def year_start(self, top_d12: float = 0, top_d34: float = 0,
                   top_d_interest: float = 0, long_repay: float = 0,
                   long_interest: float = 0, ad: float = 0,
                   info: float = 0, tax: float = 0,
                   new_long: float = 0) -> 'QuarterDecisionBuilder':
        self._d.top_discount_12 = top_d12
        self._d.top_discount_34 = top_d34
        self._d.top_discount_interest = top_d_interest
        self._d.long_loan_repay = long_repay
        self._d.long_loan_interest = long_interest
        self._d.ad_fee = ad
        self._d.info_fee = info
        self._d.tax = tax
        self._d.new_long_loan = new_long
        return self

    def expected(self, opening: float = None, ck1: float = None,
                 ck2: float = None, closing: float = None) -> 'QuarterDecisionBuilder':
        self._d.expected_opening_cash = opening
        self._d.expected_checkpoint_1 = ck1
        self._d.expected_checkpoint_2 = ck2
        self._d.expected_closing_cash = closing
        return self

    def build(self) -> QuarterDecision:
        return self._d


def parse_decision_file(file_path: str) -> Dict[int, QuarterDecision]:
    """
    从决策Excel文件解析季度决策数据

    文件格式：Sheet1，每行一个操作项，每年4列数据 + 1列合计
    年1: iloc col 1-4, 年2: col 8-11, 年3: col 15-18,
    年4: col 22-25, 年5: col 29-32
    """
    df = pd.read_excel(file_path, sheet_name='Sheet1', header=None)

    year_cols = {
        1: [1, 2, 3, 4],
        2: [15, 16, 17, 18],
        3: [29, 30, 31, 32],
        4: [43, 44, 45, 46],
        5: [57, 58, 59, 60]
    }

    decisions = {}
    q_num = 0

    for year in range(1, 6):
        for q_idx, col in enumerate(year_cols[year]):
            q_num += 1
            d = QuarterDecision(year=year, quarter=q_idx + 1)

            def get_val(row_idx):
                v = df.iloc[row_idx, col]
                if pd.isna(v):
                    return 0.0
                try:
                    return float(v)
                except (ValueError, TypeError):
                    return 0.0

            d.top_discount_12 = get_val(4)
            d.top_discount_34 = get_val(5)
            d.top_discount_interest = get_val(6)
            d.long_loan_repay = get_val(7)
            d.long_loan_interest = get_val(8)
            d.ad_fee = get_val(9)
            d.info_fee = get_val(10)
            d.tax = get_val(11)
            d.new_long_loan = get_val(12)

            d.expected_opening_cash = get_val(13)
            d.repay_short_loan = get_val(14)
            d.short_loan_interest = get_val(15)
            d.new_short_loan = get_val(17)
            d.bottom_discount_12 = get_val(19)
            d.bottom_discount_34 = get_val(20)
            d.bottom_discount_interest = get_val(21)
            d.material_cost = get_val(22)
            d.expected_checkpoint_1 = get_val(23)
            d.factory_rent = get_val(24)
            d.factory_buy = get_val(25)
            d.line_buy = get_val(26)
            d.line_sell = get_val(27)
            d.line_change = get_val(28)
            d.emergency_purchase_raw = get_val(29)
            d.processing_cost = get_val(30)
            d.expected_checkpoint_2 = get_val(31)
            d.receivables_collected = get_val(32)
            d.emergency_purchase_product = get_val(33)
            d.order_delivery_0q = get_val(34)
            d.sell_inventory = get_val(35)
            d.factory_discount = get_val(36)
            d.factory_rent_to_buy = get_val(37)
            d.factory_buy_to_rent = get_val(38)
            d.product_rnd = get_val(39)
            d.iso_fee = get_val(40)
            d.market_dev = get_val(41)
            d.maintenance_fee = get_val(42)
            d.factory_renew_rent = get_val(43)
            d.penalty = get_val(44)
            d.management_fee = get_val(45)
            d.expected_closing_cash = get_val(46)
            d.depreciation = get_val(51)
            d.line_maintenance_fee = get_val(52)

            decisions[q_num] = d

    return decisions


def parse_decisions_from_dict(data: List[Dict]) -> Dict[int, QuarterDecision]:
    """从字典列表构建决策数据"""
    decisions = {}
    for i, item in enumerate(data):
        d = QuarterDecision()
        for k, v in item.items():
            if hasattr(d, k):
                setattr(d, k, v)
        decisions[i + 1] = d
    return decisions


def parse_decision_json(file_path: str) -> Dict[int, QuarterDecision]:
    """
    从JSON文件解析季度决策数据

    支持的JSON格式：
    1. 字典格式: {"1": {...}, "2": {...}, ...} key为季度编号
    2. 列表格式: [{"year": 1, "quarter": 1, ...}, ...]
    3. 嵌套格式: {"quarters": [{"year": 1, "quarter": 1, ...}]}
    """
    import json as _json
    with open(file_path, 'r', encoding='utf-8') as f:
        data = _json.load(f)
    return parse_decision_json_data(data)


def parse_decision_markdown(file_path: str) -> Dict[int, QuarterDecision]:
    """
    从Markdown文件解析季度决策（Agent系统常用格式）

    Markdown文档应包含一个 ```json 代码块，结构与 parse_decision_json 一致。
    文档中可以包含任意说明性文字，引擎会提取第一个json代码块作为决策数据。
    """
    from .rules import _extract_json_from_markdown
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    data = _extract_json_from_markdown(content)
    if data is None:
        raise ValueError("Markdown文档中未找到 ```json 代码块")
    return parse_decision_json_data(data)


def parse_decision_markdown_string(md_text: str) -> Dict[int, QuarterDecision]:
    """从Markdown文本字符串直接解析决策（Agent系统常用）"""
    from .rules import _extract_json_from_markdown
    data = _extract_json_from_markdown(md_text)
    if data is None:
        raise ValueError("Markdown文本中未找到 ```json 代码块")
    return parse_decision_json_data(data)


def parse_decision_json_string(json_str: str) -> Dict[int, QuarterDecision]:
    """
    从JSON字符串直接解析决策（Agent系统常用）

    示例：
        decisions = parse_decision_json_string('{"1": {...}, "2": {...}}')
    """
    import json as _json
    data = _json.loads(json_str)
    return parse_decision_json_data(data)


def parse_decision_json_data(data) -> Dict[int, QuarterDecision]:
    """
    解析决策JSON数据（多种结构）

    支持：
    1. dict 格式: {"1": {...}, "2": {...}}
    2. list 格式: [{year, quarter, ...}, ...]
    3. 嵌套: {"decisions": [...]} / {"quarters": [...]}
    """
    if isinstance(data, dict):
        if 'decisions' in data:
            data = data['decisions']
        elif 'quarters' in data:
            data = data['quarters']
        # 提取后继续判断（dict or list）
        if isinstance(data, dict):
            decisions = {}
            for k, v in data.items():
                if isinstance(v, dict):
                    q_num = int(k)
                    d = _build_decision_from_dict(v, q_num)
                    decisions[q_num] = d
            return decisions

    if isinstance(data, list):
        decisions = {}
        for i, item in enumerate(data):
            if not isinstance(item, dict):
                continue
            q_num = i + 1
            if 'q_num' in item:
                q_num = int(item['q_num'])
            elif 'year' in item and 'quarter' in item:
                q_num = (int(item['year']) - 1) * 4 + int(item['quarter'])
            d = _build_decision_from_dict(item, q_num)
            decisions[q_num] = d
        return decisions

    raise ValueError(f"不支持的JSON决策数据结构: {type(data)}")


def _build_decision_from_dict(item: Dict, q_num: int) -> QuarterDecision:
    """从字典构建单个季度决策"""
    year = item.get('year', (q_num - 1) // 4 + 1)
    quarter = item.get('quarter', ((q_num - 1) % 4) + 1)
    d = QuarterDecision(year=year, quarter=quarter)
    for k, v in item.items():
        if hasattr(d, k) and k not in ('year', 'quarter'):
            setattr(d, k, v)
    return d
