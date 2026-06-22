# 提示模板 4: 实时 Markdown 字符串测试

> 用途：测试 Agent 实时拼接 Markdown 字符串并传入计算（最贴近真实 LLM 实时输出场景）。

```
请用 cashflow_skill 计算下面这组比赛现金流，规则用 Markdown 文件，决策请直接用 markdown 字符串传入：

规则文件: E:\桌面\agent再优化\推进文档\现金流工具\教材内容\agent_test\data\规则_示例.md

决策 markdown 字符串（请直接当作参数传入，不要保存为文件）:

```markdown
# 第一年决策方案

我打算第一年 Q1 申请短贷 50W，第二季度再借 30W。

```json
{
  "1": {"year": 1, "quarter": 1, "new_short_loan": 50, "management_fee": 10},
  "2": {"year": 1, "quarter": 2, "new_short_loan": 30, "material_cost": 50, "management_fee": 10},
  "3": {"year": 1, "quarter": 3, "new_short_loan": 30, "management_fee": 10},
  "4": {"year": 1, "quarter": 4, "new_short_loan": 30, "management_fee": 10}
}
```
```

要求:
1. 把上面 markdown 字符串直接作为 decisions 参数传入 calculate_cashflow
2. 引擎会自动从 ```json 代码块提取数据
3. 输出 4 季度的现金流表
```

## 期望

Agent 应当：
1. 把 markdown 字符串直接传入 `decisions` 参数
2. 引擎通过 ``` 标记识别为 Markdown
3. 解析出 4 季度数据并计算
