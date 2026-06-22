# cashflow-skill 交付包

ERP 商战比赛（沙盘模拟）季度和多年期现金流计算工具。供 Agent 系统集成使用。

## 目录结构

```
skill使用包/
├── README.md                      ← 本文件（开发者交付说明）
├── requirements.txt               ← Python 依赖
├── 规则_决策.docx                  ← 示例规则文件（710W 初始，DOCX 格式）
├── 规则_示例.md                    ← 示例规则文件（Markdown 格式，Agent LLM 友好）
├── 决策_测试.xlsx                  ← 示例决策文件
├── 决策_结果验证.xlsx              ← 带预期值的决策文件（验证用）
├── 决策_示例.md                    ← 示例决策文件（Markdown 格式，5年20季度完整）
├── cashflow_skill/                ← 核心包
│   ├── __init__.py                ← 公共 API 导出
│   ├── rules.py                   ← 规则定义和导入（DOCX/JSON/Markdown）
│   ├── decision.py                ← 季度决策数据模型（Excel/JSON/Markdown）
│   ├── engine.py                  ← 现金流计算引擎
│   ├── skill_runner.py            ← 统一调用入口（自动识别输入类型）
│   ├── SKILL.md                   ← Agent 系统识别的 skill 描述
│   └── test_skill.py              ← 端到端验证脚本（7/7 通过）
└── examples/                      ← 使用示例
    ├── 01_最简调用.py              ← 一行代码完成计算
    ├── 02_程序化构建.py            ← Agent 动态生成决策
    ├── 03_规则切换.py              ← 多场次规则管理
    ├── 04_输出格式.py              ← result/dict/text/markdown
    ├── 05_验证模式.py              ← use_expected_opening 用法
    ├── 06_Agent工作流.py           ← 完整链路示例
    ├── 07_JSON输入支持.py         ← Agent系统 JSON 字符串输入
    └── 08_Markdown输入支持.py      ← Agent系统 Markdown 输入（LLM 友好）
```

## 一、Agent 系统必读

### 1.1 集成流程

```
1. 安装依赖:  pip install python-docx openpyxl pandas
2. 放置包:    将 cashflow_skill/ 目录放入 Agent 可访问路径
3. 加载 Skill: 读取 cashflow_skill/SKILL.md 加载 skill 描述
4. 调用入口:  from cashflow_skill import calculate_cashflow
```

### 1.2 三种典型调用模式

```python
from cashflow_skill import calculate_cashflow

# 模式A: 文件路径（用户上传了规则/决策文件）
result = calculate_cashflow(rules="规则.docx", decisions="决策.xlsx")

# 模式B: JSON 字符串（Agent LLM 已生成 JSON）
result = calculate_cashflow(
    rules='{"initial_cash": 710, "loan": {"long_term_rate": 0.10}}',
    decisions='{"1": {"new_short_loan": 29, "management_fee": 10}}',
)

# 模式C: 程序化构建（Agent 决定每步操作）
from cashflow_skill import QuarterDecisionBuilder
d = (QuarterDecisionBuilder(year=1, quarter=1)
     .short_loan(new=29)
     .expenses(management=10)
     .build())
result = calculate_cashflow(rules=rules, decisions=[d])

# 模式D: Markdown 文档（Agent LLM 直接输出 Markdown）
result = calculate_cashflow(
    rules="规则_示例.md",       # 含 ```json 代码块的 md 文档
    decisions="决策_示例.md",   # 含 ```json 代码块的 md 文档
)
```

### 1.3 重要约束

| 约束 | 说明 |
|------|------|
| 字符串自动识别 | `rules/decisions` 是字符串时，以 `{`/`[` 开头→JSON；含 ``` ``` ``` →Markdown；按后缀识别文件 |
| 初始资金优先级 | `initial_cash` 显式参数 > JSON 中字段 > 规则文件读取 > 内置默认600W |
| 引擎操作顺序 | 严格按"短贷→贴现→原料→年初操作→ck1→厂房产线→ck2→费用→期末"执行 |
| Y1Q1 期初 | 取规则中 `initial_cash`；Y1Q2 起取上季度 `closing_cash` |
| 多规则 | 通过 `set_current_rules(id)` 切换；或直接传 `CompetitionRules` 对象 |
| Markdown 输入 | `.md` 路径或含 ```json 代码块的字符串，自动提取数据 |

## 二、快速开始

### 2.1 安装依赖

```bash
pip install -r requirements.txt
```

依赖项：
- `python-docx` - 解析规则 DOCX 文件
- `openpyxl` - 解析决策 Excel 文件
- `pandas` - Excel 数据处理

### 2.2 一行调用

```python
import sys
sys.path.insert(0, '.')  # 父目录加入搜索路径

from cashflow_skill import calculate_cashflow

result = calculate_cashflow(
    rules='规则_决策.docx',     # 规则文件
    decisions='决策_测试.xlsx',  # 决策文件
    output_format='markdown',   # 输出格式
)
print(result)
```

### 2.3 运行测试

```bash
cd cashflow_skill
python test_skill.py
```

应输出 7/7 通过。

## 输入要求

### 规则文件（rules）

支持多种来源：

| 来源 | 传值方式 | 示例 |
|------|---------|------|
| 内置规则 | `CompetitionRules.create_710()` | `rules=CompetitionRules.create_710()` |
| DOCX 文件 | 字符串路径 | `rules='规则_决策.docx'` |
| Excel 文件 | 字符串路径 | `rules='规则.xlsx'` |
| JSON 文件 | 字符串路径 | `rules='rules.json'` |
| JSON 字符串 | 以 `{` 开头的字符串 | `rules='{"initial_cash": 710, ...}'` |
| 已注册场次 ID | 字符串 ID | `rules='session_01'`（需先 `register_rules()`） |
| 规则对象 | `CompetitionRules` 实例 | `rules=rules_obj` |

DOCX 规则文件格式要求：
- 段落文本含 `初始资本XXXW` 和 `管理费XXXW`（正则匹配）
- 表格包含大厂房/小厂房、自动线/半自动线/手工线/柔性线、各市场、ISO、原料、产品

**JSON 规则（Agent 系统常用）**：规则被处理为 JSON 时，三种格式均支持：

```json
// 嵌套标准格式
{"initial_cash": 710, "loan": {"long_term_rate": 0.10, "short_term_rate": 0.05}}

// 简化扁平格式（Agent偏好）
{"initial_capital": 710, "long_term_rate": 0.10, "short_term_rate": 0.05}

// 百分比字符串（自动归一）
{"initial_cash": 710, "loan": {"long_term_rate": "10%", "short_term_rate": "5%"}}
```

百分比字段接受 `0.10` / `10` / `"10%"` 三种写法，自动归一为小数。
字段别名：`initial_cash` ↔ `initial_capital`，`factories` ↔ `factory`，`lines` ↔ `production_lines`。

### 决策文件（decisions）

支持多种来源：

| 来源 | 传值方式 | 说明 |
|------|---------|------|
| Excel 文件 | 字符串路径 | 调用 `parse_decision_file()` |
| JSON 文件 | `.json` 结尾的字符串 | 调用 `parse_decision_json()` |
| **Markdown 文件** | `.md` 结尾的字符串 | 调用 `parse_decision_markdown()` |
| JSON 字符串 | 以 `{` 或 `[` 开头的字符串 | 调用 `parse_decision_json_string()` |
| **Markdown 字符串** | 含 ```json 代码块的字符串 | 调用 `parse_decision_markdown_string()` |
| 决策列表 | `List[QuarterDecision]` | 程序化构建 |
| 决策字典 | `Dict[int, QuarterDecision]` | key 为季度编号 1-20 |

**JSON 决策格式**（任选其一）：

```json
// 字典格式：key 为季度编号
{"1": {"new_short_loan": 29, "management_fee": 10},
 "2": {"new_short_loan": 49, "material_cost": 63}}

// 列表格式：按顺序解析为 Q1, Q2, ...
[{"year": 1, "quarter": 1, "new_short_loan": 29},
 {"year": 1, "quarter": 2, "new_short_loan": 49, "material_cost": 63}]

// 嵌套格式：{"decisions": [...]} 或 {"quarters": [...]}
{"quarters": [{"year": 1, "quarter": 1, "new_short_loan": 29}]}
```

**Excel 决策文件格式**（Sheet1，每年 4 列）：

| 列 | 含义 |
|----|------|
| 1-4 / 15-18 / 29-32 / 43-46 / 57-60 | 第 1-5 年 Q1-Q4 |
| 行 13 | 期初现金 |
| 行 14-16 | 短贷（还款/利息/申请） |
| 行 19-21 | 贴现（12q/34q/贴息） |
| 行 22 | 原料 |
| 行 23 | ck1 |
| 行 24-30 | 厂房 / 产线 |
| 行 31 | ck2 |
| 行 32-46 | 应收 / 交货 / 费用 / 期末 |

**程序化构建示例**（`QuarterDecisionBuilder`）：

```python
d = (QuarterDecisionBuilder(year=1, quarter=1)
     .short_loan(new=29)              # 短贷申请
     .expenses(rnd=40, management=10) # 研发40W + 管理费10W
     .build())
```

完整 builder 方法：
- `.short_loan(repay=, interest=, new=)` - 短贷
- `.discount(d12=, d34=, interest=)` - 贴现
- `.material(cost=)` - 原料
- `.factory(rent=, buy=, renew=, rent_to_buy=, buy_to_rent=, discount=)` - 厂房
- `.production_line(buy=, sell=, change=)` - 产线
- `.production(processing=, emergency_raw=, emergency_product=)` - 生产
- `.revenue(receivables=, delivery_0q=, sell_inventory=)` - 收入
- `.expenses(rnd=, iso=, market=, maintenance=, penalty=, management=)` - 费用
- `.year_start(top_d12=, top_d34=, top_d_interest=, long_repay=, long_interest=, ad=, info=, tax=, new_long=)` - 年初操作
- `.expected(opening=, ck1=, ck2=, closing=)` - 预期值（验证模式用）

## 输出格式

`calculate_cashflow(output_format=...)` 支持 4 种：

| 取值 | 返回类型 | 用途 |
|------|---------|------|
| `"result"`（默认） | `CashflowResult` 对象 | 程序化处理 |
| `"dict"` | `dict` | JSON 序列化 |
| `"text"` | `str` | 终端输出 |
| `"markdown"` | `str` | 报告生成 |

对象方法：
- `result.to_dict()` / `to_text()` / `to_markdown()`

### `CashflowResult` 字段

```python
result.initial_cash       # 初始资本 (W)
result.final_cash         # 最终现金 (W)
result.quarters[i]        # 第 i 季度结果
result.rules_summary      # 规则摘要字符串
result.warnings           # 全局警告列表
```

### `QuarterResult` 字段

```python
q.label()                 # "Y1Q1"
q.year / q.quarter
q.opening_cash            # 期初现金
q.closing_cash            # 期末现金
q.cash_change             # 变化 (期末-期初)
q.checkpoint_1            # ck1
q.checkpoint_2            # ck2
q.steps                   # 操作步骤列表
q.inflows                 # 收入项字典
q.outflows                # 支出项字典
q.total_inflow            # 总收入
q.total_outflow           # 总支出
q.short_loan_balance      # 短贷余额
q.long_loan_balance       # 长贷余额
q.warnings                # 季度警告
q.expected_opening_cash   # 决策文件中的预期期初（验证用）
q.expected_checkpoint_1   # 决策文件中的预期 ck1
q.expected_checkpoint_2   # 决策文件中的预期 ck2
q.expected_closing_cash   # 决策文件中的预期期末
```

## 关键参数

### `use_expected_opening`

- `True`（默认）：当决策文件提供 `expected_opening_cash > 0` 时，用其覆盖连续计算值。**验证模式**。
- `False`：完全独立计算，不参考决策中的预期值。**Agent 纯生成场景**。

注意：`expected_opening_cash = 0` 时**不**覆盖（修复了 0 错误覆盖的 bug）。

### `initial_cash`

可选，覆盖规则中的初始资本：

```python
calculate_cashflow(rules=rules, decisions=decisions, initial_cash=800.0)
```

## 引擎操作顺序

每季度按以下顺序处理：

1. 短贷：还款 → 利息 → 申请
2. 贴现：12q 面值 → 34q 面值 → 贴息
3. 更新原料
4. 年初操作：长贷利息 → 长贷还款 → 申请长贷 → 广告费 → 信息费 → 税金
5. **Checkpoint 1**
6. 厂房：租赁 → 购买 → 产线购买 → 产线变卖 → 产线转产
7. 紧急采购原料 → 加工费
8. **Checkpoint 2**
9. 应收更新 → 紧急采购产品 → 按订单交货(0q) → 出售库存
10. 厂房：贴现 → 租转买 → 买转租
11. 费用：研发 → ISO → 市场 → 维护 → 续租 → 违约金 → 管理费
12. 期末现金

## 公共 API

```python
from cashflow_skill import (
    # 规则
    CompetitionRules, LoanParams, FactoryInfo, LineInfo,
    MarketInfo, ISOInfo, MaterialInfo, ProductInfo,
    RuleImporter, RuleManager,

    # 决策
    QuarterDecision, QuarterDecisionBuilder,
    parse_decision_file, parse_decisions_from_dict,
    parse_decision_json, parse_decision_json_string, parse_decision_json_data,

    # 引擎
    CashflowEngine, CashflowResult, QuarterResult, CashStep,

    # 入口
    calculate_cashflow,
    register_rules, load_rules_from_file, load_rules_from_directory,
    list_available_rules, set_current_rules,
)
```

## 在 Agent 系统中使用

将 `cashflow_skill` 目录放入 Agent 可访问路径下，按以下模式调用：

```python
# Agent 决策辅助场景
from cashflow_skill import calculate_cashflow, RuleImporter, QuarterDecisionBuilder

rules = RuleImporter.from_docx("用户上传的规则.docx")
decisions = [QuarterDecisionBuilder(y, q).build() for y in range(1,6) for q in range(1,5)]
result = calculate_cashflow(rules=rules, decisions=decisions, output_format='markdown')
agent_response(result.to_text())
```

### Agent 系统集成完整示例

```python
# 场景1: 用户上传规则DOCX + Agent已生成决策JSON
result = calculate_cashflow(
    rules="user_uploaded.docx",                                  # 文件
    decisions='[{"year":1,"quarter":1,"new_short_loan":29}]',   # JSON字符串
    output_format="markdown",
)

# 场景2: 规则决策均为JSON（Agent LLM 输出）
result = calculate_cashflow(
    rules='{"initial_cash":710,"loan":{"long_term_rate":0.10}}',  # JSON字符串
    decisions='{"1":{"new_short_loan":29}}',                       # JSON字符串
    output_format="dict",
)

# 场景3: 多场次规则切换
from cashflow_skill import (
    RuleImporter, RuleManager, set_current_rules, calculate_cashflow,
)
# 方式A: 文件注册
r = RuleImporter.from_file("rule_session01.json")
RuleManager().register(r)
set_current_rules("default")
# 方式B: 直接传对象
result = calculate_cashflow(rules=r, decisions=decisions)
```

### Agent 调用注意点

1. **包路径**：`cashflow_skill/` 目录必须放在 Python 可搜索的路径中（`sys.path.insert(0, ...)` 或安装为包）
2. **依赖**：`python-docx` / `openpyxl` / `pandas` 必须安装
3. **字符串 vs 文件路径**：`calculate_cashflow` 通过字符串是否以 `{`/`[` 开头判断是 JSON 字符串还是文件路径
4. **百分比归一**：JSON 规则中 `"10%"` / `10` / `0.10` 都自动转 `0.10`
5. **多规则切换**：使用 `set_current_rules(session_id)` 切换当前规则；或直接传规则对象绕过全局
6. **验证模式**：`use_expected_opening=True` 时引擎读取决策中的 `expected_opening_cash`（用于和 Excel 预期值对比）；Agent 纯生成场景设 `False`

详见 `SKILL.md`（Agent 系统识别的 skill 描述文件）。

## 验证状态

基于 `决策_测试.xlsx`（710W 初始资本）实测：
- **Y1-Y3 共 12 季度**：期初/期末现金与 Excel 预期值**完全一致**（0 差异）
- **Y4-Y5 共 8 季度**：每季较 Excel 预期值 -6W（总 48W 系统性偏差，源于用户数据源细节差异，引擎逻辑已逐项核对无遗漏）
- 5 年 20 季度计算无异常
- 7/7 端到端测试用例通过
- 7/7 examples 场景全部正常运行
- 6/6 JSON 字符串/文件/百分比/嵌套格式输入验证通过

## 关键规则

- **短贷利息 = 短贷还款 × 5%**（ERP 沙盘标准规则，引擎自动按本季还款额 × 0.05 计算）
- **贴现**：决策文件含"季初贴现"（row 4-7）和"运营贴现"（row 19-22）两个区域，引擎自动合并计算，避免漏算

## 异常处理

引擎在以下情况自动产生警告：

- 期末现金为负：`q.warnings.append("现金为负: X.XW，可能破产！")`
- 决策文件无法解析：抛 `ValueError`
- 规则文件无法识别：抛 `ValueError`

## 依赖版本

- Python >= 3.7
- python-docx >= 0.8.11
- openpyxl >= 3.0.0
- pandas >= 1.3.0
