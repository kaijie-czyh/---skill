---
name: "cashflow-skill"
description: "计算商战比赛(ERP沙盘)的季度和多年期现金流。从 DOCX/Excel/JSON/Markdown 导入比赛规则，解析 Excel/JSON/Markdown 决策文件，按严格操作顺序计算每季度 ck1/ck2/期末现金。支持规则动态切换、JSON/Markdown 字符串输入（Agent 系统常用，LLM 友好）。Invoke when user provides 决策文件/规则文件 and asks for 现金流计算/期末现金/现金校验/决策验证/规则切换/多规则计算。"
---

# 现金流计算 Skill

计算 ERP 商战比赛（沙盘模拟）的季度和多年期现金流。

## 适用场景

当用户**已经明确决策内容**（具体季度的贷款 / 采购 / 产线 / 市场 / 认证 / 广告费等操作），需要：
- 计算每季度期末现金
- 验证决策可行性
- 生成多年期（1-5 年共 20 季度）现金流汇总
- 对比引擎计算与 Excel 预期值的偏差

## 适用/不适用

| 适用 | 不适用 |
|------|--------|
| 用户已有具体决策操作 | 用户只有订单数据无决策 |
| 需要计算多季度现金变化 | 需要完整三表（资产负债/利润/现金流） |
| 需要切换不同场次规则 | 需要规则导入的语义分析 |

## 调用方式

### 方式1: 最简调用（推荐）

```python
from cashflow_skill import calculate_cashflow

result = calculate_cashflow(
    rules="规则_决策.docx",          # 规则文件路径（.docx/.xlsx/.json）
    decisions="决策_测试.xlsx",      # 决策 Excel 路径
    output_format="markdown",        # result / dict / text / markdown
)
print(result)
```

### 方式2: 程序化构建决策（Agent 辅助决策场景）

```python
from cashflow_skill import calculate_cashflow, RuleImporter, QuarterDecisionBuilder

rules = RuleImporter.from_docx("规则_决策.docx")

d1 = (QuarterDecisionBuilder(year=1, quarter=1)
     .short_loan(new=29)
     .expenses(rnd=40, management=10)
     .build())
d2 = (QuarterDecisionBuilder(year=1, quarter=2)
     .short_loan(new=49)
     .material(cost=63)
     .factory(rent=75)
     .production_line(buy=432)
     .production(processing=18)
     .expenses(management=10)
     .build())

result = calculate_cashflow(rules=rules, decisions=[d1, d2])
```

### 方式3: 切换不同规则场次

```python
from cashflow_skill import (
    load_rules_from_directory, set_current_rules, list_available_rules,
    calculate_cashflow,
)

load_rules_from_directory("测试数据/规则文件/")  # 扫描目录注册所有规则
print(list_available_rules())  # 查看已注册场次
set_current_rules("session_01")  # 切换当前规则
result = calculate_cashflow(decisions="决策_测试.xlsx")  # 使用当前规则
```

### 方式4: 直接传入 JSON（Agent 系统常用）

在 Agent 系统中，规则和决策可能已处理为 JSON 字符串。可直接传入：

```python
from cashflow_skill import calculate_cashflow

result = calculate_cashflow(
    rules='{"initial_cash": 710, "loan": {"long_term_rate": 0.10, "short_term_rate": 0.05}}',
    decisions='{"1": {"new_short_loan": 29, "management_fee": 10}, "2": {"material_cost": 63}}',
    output_format="markdown",
)
```

支持的 JSON 规则格式（任选其一）：

```json
// 格式1: 嵌套（标准）
{"initial_cash": 710, "loan": {"long_term_rate": 0.10, "short_term_rate": 0.05}}

// 格式2: 简化（Agent偏好）
{"initial_capital": 710, "long_term_rate": 0.10, "short_term_rate": 0.05}

// 格式3: 百分比字符串（自动归一为 0.10）
{"initial_cash": 710, "loan": {"long_term_rate": "10%", "short_term_rate": "5%"}}
```

支持的 JSON 决策格式：

```json
// 字典格式: key=季度编号
{"1": {"new_short_loan": 29}, "2": {"material_cost": 63}}

// 列表格式: 按顺序解析为 Q1, Q2, ...
[{"year": 1, "quarter": 1, "new_short_loan": 29}, ...]

// 嵌套格式: {"decisions": [...]} 或 {"quarters": [...]}
{"quarters": [{"year": 1, "quarter": 1, "new_short_loan": 29}]}
```

## 输入说明

### `rules` - 比赛规则

| 类型 | 说明 | 示例 |
|------|------|------|
| `str` (文件路径) | 自动识别后缀：`.docx` / `.xlsx` / `.xls` / `.json` | `"规则_决策.docx"` |
| `str` (JSON 字符串) | 以 `{` 开头被自动识别，可含 `initial_cash`/`loan`/各模块 | `'{"initial_cash": 710, ...}'` |
| `str` (规则 ID) | 需先通过 `register_rules()` 或 `load_rules_from_file()` 注册 | `"session_01"` |
| `CompetitionRules` | 直接传入规则对象 | `RuleImporter.from_docx("规则.docx")` |
| `None` | 使用当前默认规则 | — |

**DOCX 规则自动解析**：
- 段落文本正则匹配 `初始资本\s*(\d+)\s*W` 和 `管理费\s*(\d+)\s*W`
- 表格中识别大厂房/小厂房、自动线/半自动线/手工线/柔性线、各市场、ISO、原料、产品

**JSON 规则自动解析**：
- 字段别名：`initial_cash` ↔ `initial_capital`；`factories` ↔ `factory`；`lines` ↔ `production_lines` 等
- 百分比字段接受 `0.10` / `10` / `"10%"` 三种写法，自动归一化为小数

### `decisions` - 决策数据

| 类型 | 说明 |
|------|------|
| `str` (Excel 路径) | 自动调用 `parse_decision_file()` |
| `str` (JSON 文件路径) | 以 `.json` 结尾，调用 `parse_decision_json()` |
| `str` (JSON 字符串) | 以 `{` 或 `[` 开头，调用 `parse_decision_json_string()` |
| `List[QuarterDecision]` | 程序化构建的决策列表 |
| `Dict[int, QuarterDecision]` | 决策字典（key 为季度编号 1-20） |

**Excel 决策文件格式**（Sheet1，每行一个操作项，每年 4 列）：
- 年 1: pandas col 1-4, 年 2: col 15-18, 年 3: col 29-32, 年 4: col 43-46, 年 5: col 57-60
- 短贷 (行 14-16) / 贴现 (行 19-21) / 原料 (行 22) / ck1 (行 23) / 厂房产线 (行 24-30) / ck2 (行 31) / 应收交货费用 (行 32-46)

### 其他参数

| 参数 | 类型 | 默认 | 说明 |
|------|------|------|------|
| `initial_cash` | `float \| None` | `None` | 覆盖规则中的初始资本 |
| `use_expected_opening` | `bool` | `True` | True=验证模式，False=独立计算 |
| `output_format` | `str` | `"result"` | result / dict / text / markdown |

## 输出说明

`CashflowResult` 对象支持的格式：

| 格式 | 方法 | 用途 |
|------|------|------|
| 对象 | `result` | 完整结构化数据 |
| 字典 | `result.to_dict()` | JSON 序列化 |
| 文本 | `result.to_text()` | 终端输出 |
| Markdown | `result.to_markdown()` | 报告生成 |

**`CashflowResult` 关键字段**：
- `initial_cash` / `final_cash`: 初始 / 最终资本 (W)
- `quarters[i]`: 每季度结果对象 `QuarterResult`
- `rules_summary`: 所用规则摘要
- `warnings`: 全局警告列表

**`QuarterResult` 关键字段**：
- `year`, `quarter`, `label()` → `"Y1Q1"`
- `opening_cash` / `closing_cash` / `cash_change`
- `checkpoint_1` / `checkpoint_2`
- `steps`: `List[CashStep]` 操作步骤
- `inflows` / `outflows` / `total_inflow` / `total_outflow`
- `short_loan_balance` / `long_loan_balance`
- `warnings`: 季度警告（现金为负等）
- `expected_*`: 决策文件中的预期值（验证用）

## 引擎操作顺序（严格按此执行）

```
1. 短贷: 还款 → 利息 → 申请
2. 贴现: 12q 面值 → 34q 面值 → 贴息
3. 更新原料
4. 年初操作: 长贷利息 → 长贷还款 → 申请长贷 → 广告费 → 信息费 → 税金
5. ★ Checkpoint 1
6. 厂房: 租赁 → 购买 → 产线购买 → 产线变卖 → 产线转产
7. 紧急采购原料 → 加工费
8. ★ Checkpoint 2
9. 应收更新 → 紧急采购产品 → 按订单交货(0q) → 出售库存
10. 厂房: 贴现 → 租转买 → 买转租
11. 费用: 研发 → ISO → 市场 → 维护 → 续租 → 违约金 → 管理费
12. 期末现金
```

**重要约束**：
- 年初操作（广告费/税金/长贷等）发生在 ck1 之前
- `use_expected_opening=True` 时，`expected_opening_cash > 0` 才会覆盖连续计算值（防止 0 错误覆盖）

## 关键规则

- **期初现金**：Y1Q1 来自规则文件初始资本；后续季度取上一季度期末
- **贴现处理**：面值入账 + 贴息单独扣除
- **应收账款**：使用决策文件提供的值，不自行滚动计算
- **多规则支持**：贷款参数、厂房/产线/市场/ISO/原料/产品价格可按场次独立配置
- **现金为负** 自动产生警告，提示可能破产

## 公共 API 速查

```python
from cashflow_skill import (
    # 规则
    CompetitionRules, RuleImporter, RuleManager,
    LoanParams, FactoryInfo, LineInfo, MarketInfo,
    ISOInfo, MaterialInfo, ProductInfo,

    # 决策
    QuarterDecision, QuarterDecisionBuilder,
    parse_decision_file, parse_decisions_from_dict,
    parse_decision_json, parse_decision_json_string, parse_decision_json_data,
    parse_decision_markdown, parse_decision_markdown_string,

    # 引擎
    CashflowEngine, CashflowResult, QuarterResult, CashStep,

    # 入口
    calculate_cashflow,
    register_rules, load_rules_from_file, load_rules_from_directory,
    list_available_rules, set_current_rules,
)
```

## 验证状态

基于 `决策_结果验证.xlsx`（710W 初始）实测：
- Y1-Y2 共 8 个季度的 ck1/ck2/期末现金与 Excel 预期值**完全一致**
- 5 年 20 季度完整计算无异常
- 修复内容：补全 engine.py 漏算的 6 个字段（ad_fee/info_fee/tax/long_loan_interest/long_loan_repay/new_long_loan），修复 expected_opening_cash=0 时错误覆盖期初现金的 bug

## 不适用场景

- 用户只有订单数据但**无具体决策操作** → 应先辅助决策
- 需要生成完整三表（资产负债表/利润表/现金流量表）→ 本 Skill 仅计算现金变化
- 比赛规则导入的语义分析（须人工检查规则文件）

## 包内模块结构

```
cashflow_skill/
├── __init__.py          # 导出所有公共 API
├── rules.py             # 比赛规则定义和导入 (CompetitionRules / RuleImporter / RuleManager)
├── decision.py          # 季度决策数据模型 (QuarterDecision / QuarterDecisionBuilder)
├── engine.py            # 现金流计算引擎 (CashflowEngine / CashflowResult)
├── skill_runner.py      # 统一调用入口 (calculate_cashflow)
├── SKILL.md             # Agent 系统 skill 描述（本文件）
└── test_skill.py        # 端到端验证脚本
```

## 依赖

```bash
pip install python-docx openpyxl pandas
```
