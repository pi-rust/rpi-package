# rpi-plan-mode

[English](README.md)

在实现前检查项目并整理成可审阅的 Markdown 方案。规划期间开放 `read`、`bash`、`docs` 和 `plan_mode_complete`。`bash` 只用于非修改性检查，工具限制按名称执行。

## 开始和提交方案

```text
/plan <需求>
/plan show
/plan exit
```

模型也可以调用 `plan_mode_start` 并携带可选的 `request`。完成后调用 `plan_mode_complete`，提交范围、文件、关键决策、风险和验收步骤。方案去除首尾空白后最多 50,000 个 Unicode 字符，提交成功后保存方案并恢复原工具集。审批与执行由后续流程负责。

[规划模式实现](src/lib.rs) · [依赖图调度](../rpi-orchestrator/README.zh-CN.md)
