# 提示模板 1: Excel + DOCX 文件路径测试

> 用途：把这段提示直接发给 Trae Agent，测试 Agent 是否能正确从 .xlsx + .docx 文件路径调用 skill。

```
请使用 cashflow_skill 计算下面比赛的现金流：

规则文件: E:\桌面\agent再优化\推进文档\现金流工具\教材内容\agent_test\data\规则_决策.docx
决策文件: E:\桌面\agent再优化\推进文档\现金流工具\教材内容\agent_test\data\决策_测试.xlsx

要求:
1. 使用 calculate_cashflow 函数
2. 输出 5 年 20 季度的期末现金
3. 标注最终现金为正还是为负
4. 用 markdown 表格展示

请运行后给我结果。
```

## 期望

Agent 应当：
1. 加载 `cashflow_skill/SKILL.md` 找到入口
2. 调用 `calculate_cashflow(rules="...docx", decisions="...xlsx")`
3. 展示完整 20 季度表格

## 预期结果（baseline）

- 初始资本: 710W
- 最终现金: 取决于决策，应在 -200 ~ +500W 区间
- 5 年共 20 季度
