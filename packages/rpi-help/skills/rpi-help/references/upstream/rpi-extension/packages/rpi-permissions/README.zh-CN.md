# rpi-permissions

[English](README.md)

查看和维护 `.pi/permissions.json` 中的工具调用规则。规则格式为 `Tool(pattern)`，匹配用 `*` 通配，优先匹配拒绝规则。某工具存在允许规则时，未被允许规则覆盖的调用会被拒绝。

## 查询规则

运行 `permissions` 的 `list` 查看规则，再将实际工具名和参数传给 `check`。`check` 按字面匹配参数。

```json
{"action":"list"}
{"action":"check","tool":"Read","value":"src/lib.rs"}
```

项目没有策略文件时，依次查找 `$RPI_AGENT_DIR/permissions.json` 或 `~/.pi/agent/permissions.json`。经用户授权后，`grant` 和 `revoke` 始终写项目策略，必要时先以全局规则为起点。宿主需要将策略结果接入 `before_tool_call` 才能在执行前应用它。

[规则与工具实现](src/lib.rs)
