# 提示模板 3: Markdown 文档测试

> 用途：测试 Agent 接收 Markdown 文档输入的能力（LLM 友好场景）。

```
请用 cashflow_skill 读取以下两个 Markdown 文档并计算现金流：

- 规则文件: E:\桌面\agent再优化\推进文档\现金流工具\教材内容\agent_test\data\规则_示例.md
- 决策文件: E:\桌面\agent再优化\推进文档\现金流工具\教材内容\agent_test\data\决策_示例.md

要求:
1. 直接传 .md 文件路径给 calculate_cashflow
2. 引擎会自动从文档的 ```json 代码块提取数据
3. 输出 5 年 20 季度的现金流汇总
4. 用 markdown 表格展示前 8 季度
```

## 期望

Agent 应当：
1. 把 .md 路径作为参数传入
2. 引擎识别为 Markdown 文件并提取 ` ```json ` 代码块
3. 解析出完整的 20 季度数据

## 关键验证点

- 与 Excel 路径输入在相同数据下应完全一致
- 决策_示例.md 含 5 年 20 季度完整数据
- 规则_示例.md 是 Markdown 格式的 710W 比赛规则
