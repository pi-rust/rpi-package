---
name: rpi-session-resources
description: 配置或排查 pi-rust 原生 JSONL RPC 会话启动资源。适用于 --resource-config、main_package、常驻指令、精确工具白名单、get_resource_state 和技能可见性。
---

# 配置原生 RPC 会话资源

`rpi --mode rpc --resource-config ./resources.json` 为该会话启用精确资源选择。先确认生效的工作目录和宿主支持的资源配置版本。下面的项目示例需要已经安装 `team-agent` Package，且包内存在 `prompts/system.md`。

```json
{
  "version": 1,
  "main_package": {
    "name": "team-agent",
    "scope": "project",
    "instructions": ["prompts/system.md"]
  },
  "tools": { "mode": "only", "names": ["read"] }
}
```

- `main_package` 最多选择一个包。`scope` 可为 `project` 或 `global`。解析范围固定，跨作用域同名包应显式核对。`main_package.instructions` 使用包内相对路径，选择每轮使用的常驻指令。
- 顶层 `skills` 可添加明确的文件或目录，`extensions` 接收明确的动态库文件，`instructions` 接收额外常驻指令文件。顶层相对路径以生效的会话工作目录为准。检查资源路径和技能名重复的诊断。
- `tools.mode` 可用 `default`、`only`、`none`。`only` 填真实注册的工具名，`none` 发送零个模型工具。核对有效 `read` 工具和技能的 `disable-model-invocation`，两者共同影响技能是否展示给模型。

在启动后的 JSONL 通道发送 `{"type":"get_resource_state","id":"resources-1","version":1}`。检查响应是否成功，再核对实际加载的技能、扩展、指令和 `modelEffectiveTools`。申请替换已运行会话的资源时，从新会话或宿主支持的显式空闲切换流程进入，并读回新的绑定。

[pi-rust 精确资源选择协议](https://github.com/bigfish1913/pi-rust/blob/main/docs/resource-selection-rpc.md)
