"""
比赛规则引擎 - 支持多场次规则配置和导入

规则层次：
1. CompetitionRules: 完整规则配置（贷款/厂房/产线/市场/ISO/原料/产品）
2. RuleImporter: 从DOCX/Excel/JSON导入规则
3. RuleManager: 管理多场次规则，按session_id索引
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
import json
import os


def _normalize_percent(value):
    """
    标准化百分比输入：'10%' / '10' / 0.10 都转为 0.10
    - 字符串带%: 去掉%除以100
    - 数值>1: 当作百分比数(10→0.10)
    - 数值<=1: 已经是小数
    """
    if isinstance(value, str):
        value = value.strip().rstrip('%')
        try:
            value = float(value)
        except (ValueError, TypeError):
            return 0.0
    if value > 1:
        return value / 100.0
    return float(value)


def _extract_json_from_markdown(md_text: str):
    """
    从Markdown文本中提取第一个 ```json 代码块并解析为dict

    支持格式:
    - ```json\\n{...}\\n```
    - ```\\n{...}\\n``` (无语言标识)
    - 多余的json块将被忽略(只取第一个)
    """
    import re
    # 优先匹配带 json 标识的代码块
    patterns = [
        r'```json\s*\n(.*?)\n```',
        r'```\s*\n(\{.*?\})\n```',
    ]
    for pattern in patterns:
        m = re.search(pattern, md_text, re.DOTALL)
        if m:
            try:
                return json.loads(m.group(1).strip())
            except json.JSONDecodeError:
                continue
    return None


@dataclass
class LoanParams:
    long_term_rate: float = 0.10
    short_term_rate: float = 0.05
    discount_rate_12: float = 0.10
    discount_rate_34: float = 0.125
    max_long_term_years: int = 4
    long_term_multiple: float = 3.0
    short_term_multiple: float = 2.0


@dataclass
class FactoryInfo:
    name: str = ""
    buy_price: float = 0.0
    rent_price: float = 0.0
    sell_price: float = 0.0
    capacity: int = 0
    usage_limit: int = 0
    score: int = 0


@dataclass
class LineInfo:
    name: str = ""
    investment_per_quarter: float = 0.0
    install_period: int = 0
    production_cycle: int = 0
    conversion_fee: float = 0.0
    conversion_period: int = 0
    maintenance_fee: float = 0.0
    residual_value: float = 0.0
    depreciation_amount: float = 0.0
    depreciation_years: int = 0
    score: int = 0


@dataclass
class MarketInfo:
    name: str = ""
    annual_fee: float = 0.0
    development_time: int = 0
    score: int = 0


@dataclass
class ISOInfo:
    name: str = ""
    annual_fee: float = 0.0
    development_time: int = 0
    score: int = 0


@dataclass
class MaterialInfo:
    name: str = ""
    unit_price: float = 0.0
    lead_time: int = 0


@dataclass
class ProductInfo:
    name: str = ""
    processing_fee: float = 0.0
    quarterly_rnd_fee: float = 0.0
    development_time: int = 0
    direct_cost: float = 0.0
    score: int = 0
    bom: Dict[str, int] = field(default_factory=dict)


@dataclass
class CompetitionRules:
    competition_name: str = "默认比赛"
    session_id: str = "default"
    initial_cash: float = 600.0
    management_fee: float = 10.0
    loan: LoanParams = field(default_factory=LoanParams)
    factories: Dict[str, FactoryInfo] = field(default_factory=dict)
    lines: Dict[str, LineInfo] = field(default_factory=dict)
    markets: Dict[str, MarketInfo] = field(default_factory=dict)
    iso_certs: Dict[str, ISOInfo] = field(default_factory=dict)
    materials: Dict[str, MaterialInfo] = field(default_factory=dict)
    products: Dict[str, ProductInfo] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        import dataclasses
        return dataclasses.asdict(self)

    def summary(self) -> str:
        lines = [
            f"比赛: {self.competition_name} ({self.session_id})",
            f"初始资本: {self.initial_cash}W | 管理费: {self.management_fee}W/季",
            f"长贷: {self.loan.long_term_rate*100:.0f}% | 短贷: {self.loan.short_term_rate*100:.0f}%",
            f"贴现12q: {self.loan.discount_rate_12*100:.0f}% | 贴现34q: {self.loan.discount_rate_34*100:.1f}%",
            f"厂房: {len(self.factories)} | 产线: {len(self.lines)} | 市场: {len(self.markets)}",
            f"ISO: {len(self.iso_certs)} | 原料: {len(self.materials)} | 产品: {len(self.products)}",
        ]
        return "\n".join(lines)

    @classmethod
    def create_standard(cls) -> 'CompetitionRules':
        rules = cls(
            competition_name="标准商战",
            session_id="standard",
            initial_cash=600.0,
            management_fee=10.0,
        )
        rules.loan = LoanParams(
            long_term_rate=0.10, short_term_rate=0.05,
            discount_rate_12=0.10, discount_rate_34=0.125,
        )
        return rules

    @classmethod
    def create_710(cls) -> 'CompetitionRules':
        rules = cls(
            competition_name="标准商战(710W)",
            session_id="standard_710",
            initial_cash=710.0,
            management_fee=10.0,
        )
        rules.loan = LoanParams(
            long_term_rate=0.10, short_term_rate=0.05,
            discount_rate_12=0.10, discount_rate_34=0.125,
        )
        return rules


class RuleImporter:
    """从多种格式导入比赛规则"""

    @staticmethod
    def from_docx(file_path: str) -> CompetitionRules:
        from docx import Document
        import re
        doc = Document(file_path)
        rules = CompetitionRules()
        rules.competition_name = os.path.basename(file_path)

        # 解析段落文本中的参数（初始资本、管理费等）
        for para in doc.paragraphs:
            text = para.text.strip()
            if not text:
                continue
            # 匹配"初始资本710W、管理费10W"等格式
            match = re.search(r'初始资本\s*(\d+)\s*W', text)
            if match:
                rules.initial_cash = float(match.group(1))
            match = re.search(r'管理费\s*(\d+)\s*W', text)
            if match:
                rules.management_fee = float(match.group(1))

        # 解析表格
        for table in doc.tables:
            rows = []
            for row in table.rows:
                cells = [cell.text.strip() for cell in row.cells]
                rows.append(cells)

            RuleImporter._parse_table(rows, rules)

        return rules

    @staticmethod
    def from_excel(file_path: str) -> CompetitionRules:
        import pandas as pd
        rules = CompetitionRules()
        rules.competition_name = os.path.basename(file_path)

        xls = pd.ExcelFile(file_path)
        for sheet_name in xls.sheet_names:
            df = pd.read_excel(file_path, sheet_name=sheet_name, header=None)
            RuleImporter._parse_excel_sheet(sheet_name, df, rules)

        return rules

    @staticmethod
    def from_json(file_path: str) -> CompetitionRules:
        """
        从JSON文件导入规则

        支持两种JSON格式：
        1. 标准格式: {"initial_cash": 710, "loan": {...}, "factories": [...], ...}
        2. 简化格式: {"initial_capital": 710, "long_term_rate": 0.10, ...}
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return RuleImporter._parse_rules_data(data)

    @staticmethod
    def from_json_string(json_str: str) -> CompetitionRules:
        """
        从JSON字符串直接解析规则（Agent系统常用）

        示例：
            rules = RuleImporter.from_json_string('{"initial_cash": 710, ...}')
        """
        data = json.loads(json_str)
        return RuleImporter._parse_rules_data(data)

    @staticmethod
    def _parse_rules_data(data: Dict[str, Any]) -> CompetitionRules:
        """解析规则字典数据"""
        rules = CompetitionRules()
        rules.competition_name = data.get('competition_name', data.get('name', 'JSON导入'))
        rules.session_id = data.get('session_id', data.get('id', 'json_import'))
        rules.initial_cash = float(data.get('initial_cash', data.get('initial_capital', 600.0)))
        rules.management_fee = float(data.get('management_fee', 10.0))

        # 解析贷款参数（支持嵌套或扁平）
        loan_data = data.get('loan', {})
        if not loan_data and ('long_term_rate' in data or 'short_term_rate' in data):
            # 扁平格式
            loan_data = {k: v for k, v in data.items()
                        if hasattr(rules.loan, k) and k not in ('initial_cash', 'management_fee')}
        for k, v in loan_data.items():
            if hasattr(rules.loan, k):
                v = _normalize_percent(v) if 'rate' in k or 'discount' in k else v
                setattr(rules.loan, k, v)

        # 解析各模块
        for item in data.get('factories', data.get('factory', [])):
            fi = FactoryInfo(**{k: v for k, v in item.items() if hasattr(FactoryInfo, k)})
            rules.factories[item.get('id', item.get('name', ''))] = fi

        for item in data.get('lines', data.get('production_lines', [])):
            li = LineInfo(**{k: v for k, v in item.items() if hasattr(LineInfo, k)})
            rules.lines[item.get('id', item.get('name', ''))] = li

        for item in data.get('products', data.get('product', [])):
            item_copy = dict(item)
            bom = item_copy.pop('bom', item_copy.pop('bill_of_materials', {}))
            pi = ProductInfo(**{k: v for k, v in item_copy.items() if hasattr(ProductInfo, k)})
            pi.bom = bom
            rules.products[item_copy.get('id', item_copy.get('name', ''))] = pi

        for item in data.get('materials', data.get('material', [])):
            mi = MaterialInfo(**{k: v for k, v in item.items() if hasattr(MaterialInfo, k)})
            rules.materials[item.get('id', item.get('name', ''))] = mi

        for item in data.get('markets', data.get('market', [])):
            mi = MarketInfo(**{k: v for k, v in item.items() if hasattr(MarketInfo, k)})
            rules.markets[item.get('id', item.get('name', ''))] = mi

        for item in data.get('iso_certs', data.get('iso', [])):
            ii = ISOInfo(**{k: v for k, v in item.items() if hasattr(ISOInfo, k)})
            rules.iso_certs[item.get('id', item.get('name', ''))] = ii

        return rules

    @staticmethod
    def from_file(file_path: str) -> CompetitionRules:
        ext = os.path.splitext(file_path)[1].lower()
        if ext == '.docx':
            return RuleImporter.from_docx(file_path)
        elif ext in ('.xls', '.xlsx'):
            return RuleImporter.from_excel(file_path)
        elif ext == '.json':
            return RuleImporter.from_json(file_path)
        elif ext == '.md':
            return RuleImporter.from_markdown(file_path)
        else:
            raise ValueError(f"不支持的规则文件格式: {ext}")

    @staticmethod
    def from_markdown(file_path: str) -> CompetitionRules:
        """
        从Markdown文件导入规则（Agent系统常用格式）

        Markdown文档应包含一个 ```json 代码块，包含与 from_json 相同的结构。
        文档中可以包含任意说明性文字，引擎会提取第一个json代码块作为规则数据。

        示例 markdown 文件结构:
        ```
        # 比赛规则说明
        这是某场商战比赛的规则...

        ## 贷款参数
        ```json
        {
          "initial_cash": 710,
          "loan": {"long_term_rate": 0.10, "short_term_rate": 0.05}
        }
        ```
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        return RuleImporter.from_markdown_string(content)

    @staticmethod
    def from_markdown_string(md_text: str) -> CompetitionRules:
        """从Markdown文本字符串直接解析规则（Agent系统常用）"""
        data = _extract_json_from_markdown(md_text)
        if data is None:
            raise ValueError("Markdown文档中未找到 ```json 代码块")
        return RuleImporter._parse_rules_data(data)

    @staticmethod
    def _parse_table(rows: List[List[str]], rules: CompetitionRules):
        if not rows:
            return
        header = rows[0]
        header_text = " ".join(header).lower()
        # 合并所有行文本用于识别表格类型（已转小写）
        all_text = " ".join([" ".join(r) for r in rows]).lower()

        if any(kw in header_text for kw in ['贷款', '利率']) or '贴现' in all_text:
            RuleImporter._parse_loan_table(rows, rules)
        elif any(kw in all_text for kw in ['大厂房', '中厂房', '小厂房']):
            RuleImporter._parse_factory_table(rows, rules)
        elif any(kw in all_text for kw in ['超级手工线', '自动线', '柔性线', '租赁线', '手工线']):
            RuleImporter._parse_line_table(rows, rules)
        elif any(kw in header_text for kw in ['市场']) or any(kw in all_text for kw in ['本地', '区域', '国内', '亚洲', '国际']):
            RuleImporter._parse_market_table(rows, rules)
        elif any(kw in all_text for kw in ['iso9000', 'iso14000']):
            RuleImporter._parse_iso_table(rows, rules)
        elif any(kw in all_text for kw in [' r1', ' r2', ' r3', ' r4', ' r5']) and '购买单价' in header_text:
            RuleImporter._parse_material_table(rows, rules)
        elif any(kw in all_text for kw in [' p1', ' p2', ' p3', ' p4', ' p5']) and ('加工费' in header_text or '直接成本' in header_text):
            RuleImporter._parse_product_table(rows, rules)

    @staticmethod
    def _parse_loan_table(rows, rules):
        import re
        for row in rows[1:]:
            if len(row) < 2:
                continue
            label = row[0].strip()
            value_text = row[1].strip()

            # 解析利率数值（可能带%或括号说明）
            def extract_rate(text):
                # 匹配"10%"或"10（xxx）"格式
                m = re.search(r'(\d+(?:\.\d+)?)\s*%', text)
                if m:
                    val = float(m.group(1))
                    return val / 100 if val > 1 else val
                return None

            if '长贷' in label or '长期' in label:
                rate = extract_rate(value_text)
                if rate is not None:
                    rules.loan.long_term_rate = rate
            elif '短贷' in label or '短期' in label:
                rate = extract_rate(value_text)
                if rate is not None:
                    rules.loan.short_term_rate = rate
            elif '贴现' in label:
                # 支持同一行中包含多个贴现率：8%（1季、2季），11%（3季、4季）
                # 或 8%（1、2季） 11%（3、4季）等变体
                rates = re.findall(r'(\d+(?:\.\d+)?)\s*%\s*（[^）]*[12][^）]*[12]）', value_text)
                for i, r in enumerate(rates):
                    val = float(r) / 100 if float(r) > 1 else float(r)
                    if i == 0:
                        rules.loan.discount_rate_12 = val
                    elif i == 1:
                        rules.loan.discount_rate_34 = val
                # 也支持"贴现12"或"贴现34"作为标签行
                if '12' in label or ('1' in label and '2' in label):
                    rate = extract_rate(value_text)
                    if rate is not None:
                        rules.loan.discount_rate_12 = rate
                if '34' in label or ('3' in label and '4' in label):
                    rate = extract_rate(value_text)
                    if rate is not None:
                        rules.loan.discount_rate_34 = rate

    @staticmethod
    def _parse_factory_table(rows, rules):
        for row in rows[1:]:
            if len(row) < 3:
                continue
            try:
                fi = FactoryInfo(
                    name=row[1].strip(),  # row[0]是ID，row[1]是名称
                    buy_price=float(row[2]),
                    rent_price=float(row[3]),
                    sell_price=float(row[4]) if len(row) > 4 else 0,
                    capacity=int(float(row[5])) if len(row) > 5 else 0,
                )
                rules.factories[fi.name] = fi
            except (ValueError, IndexError):
                continue

    @staticmethod
    def _parse_line_table(rows, rules):
        for row in rows[1:]:
            if len(row) < 3:
                continue
            try:
                li = LineInfo(
                    name=row[1].strip(),  # row[0]是ID，row[1]是名称
                    investment_per_quarter=float(row[2]),
                    install_period=int(float(row[3])),
                    production_cycle=int(float(row[4])) if len(row) > 4 else 1,
                    conversion_fee=float(row[5]) if len(row) > 5 else 0,
                    maintenance_fee=float(row[6]) if len(row) > 6 else 0,
                    residual_value=float(row[7]) if len(row) > 7 else 0,
                )
                rules.lines[li.name] = li
            except (ValueError, IndexError):
                continue

    @staticmethod
    def _parse_market_table(rows, rules):
        for row in rows[1:]:
            if len(row) < 2:
                continue
            try:
                mi = MarketInfo(
                    name=row[1].strip(),  # row[0]是ID，row[1]是名称
                    annual_fee=float(row[2]) if len(row) > 2 else 0,
                    development_time=int(float(row[3])) if len(row) > 3 else 1,
                )
                rules.markets[mi.name] = mi
            except (ValueError, IndexError):
                continue

    @staticmethod
    def _parse_iso_table(rows, rules):
        for row in rows[1:]:
            if len(row) < 2:
                continue
            try:
                ii = ISOInfo(
                    name=row[1].strip(),  # row[0]是ID，row[1]是名称
                    annual_fee=float(row[2]) if len(row) > 2 else 0,
                    development_time=int(float(row[3])) if len(row) > 3 else 1,
                )
                rules.iso_certs[ii.name] = ii
            except (ValueError, IndexError):
                continue

    @staticmethod
    def _parse_material_table(rows, rules):
        for row in rows[1:]:
            if len(row) < 2:
                continue
            try:
                mi = MaterialInfo(
                    name=row[1].strip(),  # row[0]是ID，row[1]是名称
                    unit_price=float(row[2]) if len(row) > 2 else 0,
                    lead_time=int(float(row[3])) if len(row) > 3 else 1,
                )
                rules.materials[mi.name] = mi
            except (ValueError, IndexError):
                continue

    @staticmethod
    def _parse_product_table(rows, rules):
        for row in rows[1:]:
            if len(row) < 2:
                continue
            try:
                pi = ProductInfo(
                    name=row[1].strip(),  # row[0]是ID，row[1]是名称
                    processing_fee=float(row[2]) if len(row) > 2 else 0,
                    quarterly_rnd_fee=float(row[3]) if len(row) > 3 else 0,
                    development_time=int(float(row[4])) if len(row) > 4 else 1,
                )
                rules.products[pi.name] = pi
            except (ValueError, IndexError):
                continue

    @staticmethod
    def _parse_excel_sheet(sheet_name, df, rules):
        pass


class RuleManager:
    """管理多场次比赛规则"""

    def __init__(self):
        self._rules: Dict[str, CompetitionRules] = {}
        self._current_session: Optional[str] = None

    def register(self, rules: CompetitionRules):
        self._rules[rules.session_id] = rules

    def get(self, session_id: str) -> Optional[CompetitionRules]:
        return self._rules.get(session_id)

    def set_current(self, session_id: str) -> bool:
        if session_id in self._rules:
            self._current_session = session_id
            return True
        return False

    def current(self) -> Optional[CompetitionRules]:
        if self._current_session:
            return self._rules.get(self._current_session)
        return None

    def list_sessions(self) -> List[str]:
        return list(self._rules.keys())

    def import_and_register(self, file_path: str, session_id: Optional[str] = None) -> CompetitionRules:
        rules = RuleImporter.from_file(file_path)
        if session_id:
            rules.session_id = session_id
        self.register(rules)
        return rules

    def load_directory(self, dir_path: str):
        for fname in os.listdir(dir_path):
            ext = os.path.splitext(fname)[1].lower()
            if ext in ('.docx', '.xls', '.xlsx', '.json'):
                try:
                    fpath = os.path.join(dir_path, fname)
                    rules = RuleImporter.from_file(fpath)
                    self.register(rules)
                except Exception:
                    pass
