# 提示模板 2: JSON 字符串测试

> 用途：测试 Agent 接收 JSON 字符串输入的能力（最常见的 Agent LLM 输出场景）。

```
请用 cashflow_skill 计算以下比赛的现金流。

## 规则（JSON 字符串）
```json
{"initial_cash": 710, "loan": {"long_term_rate": 0.10, "short_term_rate": 0.05}, "management_fee": 10}
```

## 决策（JSON 字符串）
```json
{
  "1": {"year": 1, "quarter": 1, "new_short_loan": 29, "management_fee": 10},
  "2": {"year": 1, "quarter": 2, "new_short_loan": 49, "material_cost": 63, "factory_rent": 75, "production_line_buy": 432, "processing_fee": 18, "management_fee": 10},
  "3": {"year": 1, "quarter": 3, "new_short_loan": 30, "management_fee": 10},
  "4": {"year": 1, "quarter": 4, "new_short_loan": 30, "management_fee": 10}
}
```

要求:
1. 直接把这两个 JSON 字符串作为参数传给 calculate_cashflow
2. 输出 4 季度的现金流表
3. 验证 Y1Q1 期末现金是不是 689W
```

## 期望

Agent 应当：
1. 把 JSON 字符串直接传入 `rules` 和 `decisions` 参数
2. 引擎自动识别为 JSON 字符串（以 `{` 开头）
3. 输出 4 季度完整结果

## 关键验证点

- Y1Q1 期末应为 689W（与 Excel 路径结果一致）
- Y1Q2 期末应在 800W 附近
