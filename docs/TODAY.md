# 当前任务｜2026-08-12

## 当前目标

按照 Cases / Methods / Skills / Workflows 四层结构重构项目表达，并以 Case 01 为锚点启动规则版日报 V2。

## 本轮已完成

- [x] 重写顶层 README，明确中文求职展示定位
- [x] 明确 Cases、Methods、Skills、Workflows 的职责和关系
- [x] 将 Agent 与 Harness 调整为条件式工程演进方向
- [x] 建立指标树异常诊断 Method
- [x] 建立异常识别与指标树下钻 Skill 契约
- [x] 建立 Case 01 Workflow
- [x] 同步项目定位、架构和路线图

## 下一步

- [ ] 确认异常检测的比较基线、阈值与优先级规则
- [ ] 定义结构化诊断结果 Schema
- [ ] 实现核心指标异常识别 Skill
- [ ] 实现指标树下钻诊断 Skill
- [ ] 对照 `GOLD_STANDARD.md` 建立自动验收
- [ ] 将结构化诊断结果接入 LLM 表达层

## 暂不开展

- Agent 自主选路
- Harness Runtime
- Multi-Agent、Memory、MCP 和 Dashboard

这些方向需由具体业务需求触发，不先建设空壳。
