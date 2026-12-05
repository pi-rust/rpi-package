# rpi-workflow

[English](README.md)

把一组普通 rpi 工具调用保存为版本化的项目工作流，并通过 `workflow` 执行。定义保存在工作区的 `.rpi/workflows/`。运行固定所选版本，进度写入当前会话分支。

## 从示例开始

```sh
rpi install rpi-workflow --path packages/rpi-workflow
```

同时加载 `rpi-todo`。将 [Todo 模板](examples/todo-follow-up.json) 作为 `template`，以 `id: "follow-up"` 调用 `create`。再检查输入和活跃工具，最后运行已检查的版本。

```json
{"action":"check","id":"follow-up","input":{"text":"Review the release notes"}}
{"action":"run","id":"follow-up","revision":1,"input":{"text":"Review the release notes"}}
{"action":"status","id":"follow-up"}
```

工作流最多包含 32 个顺序步骤。每步可以引用工作流输入或此前步骤的结构化结果。`check` 检查定义、已知参数大小和工具可用性。实际权限由宿主在调用工具时判断。

如果状态为 `outcome_unconfirmed`，先核对未确认步骤的副作用。之后可带准确的 `acknowledgeRunId` 开启一次新执行，新执行从第一步开始。
