# 工具、命令与能力索引

完整的发行与安装元数据见 [原生扩展机器可读目录](upstream/rpi-extension/catalog/packages.json)。各扩展的全部 README 和本地文件见 [扩展索引](upstream/rpi-extension/INDEX.md)。目录的 `tool` 字段会同时描述模型工具、斜杠命令或 CLI 入口，查源码的注册函数和对应版本确认精确名称与参数。

| 类别 | 入口 | 提供方与确认路径 |
| --- | --- | --- |
| 内置文件和命令 | `read`、`bash`、`edit`、`write`、`docs`，Windows 默认还注册 `powershell` | [宿主内置工具](upstream/pi-rust/docs/rpi-tool/user-guide.md#4-内置工具) · [`rpi-tools`](upstream/pi-rust/crates/rpi-tools/README.md) |
| 对话和旁路问答 | `ask_user`、`/ask_user`，`/btw` | [rpi-ask-user](upstream/rpi-extension/packages/rpi-ask-user/README.md) · [rpi-btw](upstream/rpi-extension/packages/rpi-btw/README.md) |
| 只读规划与计划保存 | `plan_mode_start`、`plan_mode_complete`、`/plan` | [rpi-plan-mode](upstream/rpi-extension/packages/rpi-plan-mode/README.md)，需要宿主支持规划期间调整工具集 |
| 宿主管理的子 Agent | `delegate_task` | [rpi-subagents](upstream/rpi-extension/packages/rpi-subagents/README.md) · [宿主能力](upstream/pi-rust/docs/extensions/subagents.md) |
| 子进程、依赖图和调度 | `subagent`、`plan`、`dispatch` | [rpi-orchestrator](upstream/rpi-extension/packages/rpi-orchestrator/README.md) |
| 工作流与执行组合 | `workflow`、`codemode` | [rpi-workflow](upstream/rpi-extension/packages/rpi-workflow/README.md) · [rpi-codemode](upstream/rpi-extension/packages/rpi-codemode/README.md) · [ToolProgram](upstream/pi-rust/docs/extensions/tool-program.md) |
| 任务、目标、持久执行和后台命令 | `todo`、`goal`、`goal_complete`、`goal_blocked`、`goal_wait`、`durable`、`background`、`jobs` | [rpi-todo](upstream/rpi-extension/packages/rpi-todo/README.md) · [rpi-goal](upstream/rpi-extension/packages/rpi-goal/README.md) · [原生 durable](upstream/pi-rust/docs/architecture/native-durable-session.md) · [rpi-background-tasks](upstream/rpi-extension/packages/rpi-background-tasks/README.md) |
| 会话记忆与代码导航 | `zoom`、`search`、`code_lens`、`codegraph_search`、`codegraph_node`、`codegraph_callers`、`codegraph_callees`、`codegraph_impact`、`codegraph_explore`、`codegraph_files`、`codegraph_status` | [rpi-optchat](upstream/rpi-extension/packages/rpi-optchat/README.md) · [rpi-lens](upstream/rpi-extension/packages/rpi-lens/README.md) · [rpi-codegraph](upstream/rpi-extension/packages/rpi-codegraph/README.md) |
| 检索、网页和编辑诊断 | `websearch`、`webfetch`，可替换的 `edit` | [rpi-websearch](upstream/rpi-extension/packages/rpi-websearch/README.md) · [rpi-webfetch](upstream/rpi-extension/packages/rpi-webfetch/README.md) · [rpi-edit-diagnostics](upstream/rpi-extension/packages/rpi-edit-diagnostics/README.md) |
| 外部 MCP 与 rpi 作为 MCP 服务 | `mcp_list`、`mcp_call`、`mcp_resource`、`mcp_request`；`--mcp` 与桥接程序 | [rpi-mcp-adapter](upstream/rpi-extension/packages/rpi-mcp-adapter/README.md) · [rpi-mcp-server](upstream/rpi-extension/packages/rpi-mcp-server/README.md) |
| 会话、节点和网络桥接 | `rpc_server`、`rpc_client`，`--server`、`--node`、`--http`、`--webserver`、`--acp`、`--webui=openwebui`、`--a2a` | [rpi-server](upstream/rpi-extension/packages/rpi-server/README.md) · [rpi-node](upstream/rpi-extension/packages/rpi-node/README.md) · [rpi-http](upstream/rpi-extension/packages/rpi-http/README.md) · [rpi-web](upstream/rpi-extension/packages/rpi-web/README.md) · [rpi-acp](upstream/rpi-extension/packages/rpi-acp/README.md) · [rpi-ui-adapter](upstream/rpi-extension/packages/rpi-ui-adapter/README.md) · [rpi-a2a](upstream/rpi-extension/packages/rpi-a2a/README.md) |
| 消息与办公 | `im_message_server`、`mess_read`、`mess_send` 和 `office_*` 工具 | [rpi-im-message](upstream/rpi-extension/packages/rpi-im-message/README.md) · [rpi-mess](upstream/rpi-extension/packages/rpi-mess/README.md) · [rpi-office](upstream/rpi-extension/packages/rpi-office/README.zh-CN.md) |
| 权限、监控、语音和模型 | `permissions`、`--permission-gate`、`/stats`、`/voice`、`langfuse_trace`、`langfuse_score`、`langfuse_prompt`，以及 Provider 注册 | [rpi-permissions](upstream/rpi-extension/packages/rpi-permissions/README.md) · [权限确认](upstream/rpi-extension/packages/rpi-permission-gate/README.md) · [rpi-run-stats](upstream/rpi-extension/packages/rpi-run-stats/README.md) · [rpi-voice](upstream/rpi-extension/packages/rpi-voice/README.md) · [rpi-langfuse](upstream/rpi-extension/packages/rpi-langfuse/README.md) · [rpi-provider](upstream/rpi-extension/packages/rpi-provider/README.md) |
| WorkrPi 桌面命令、面板、工具和依赖 | 插件 ID 和 `plugin.json` 里的贡献及依赖，按安装版本核对 | [rpi-plugins](upstream/rpi-plugins/README.md) · [插件规范](upstream/rpi-plugins/docs/PLUGIN_SPEC.md) · [WorkrPi 资源](upstream/rpi-work/docs/architecture/resources.md) |

## 用哪些证据确认工具可用

1. **已发布**：查看扩展、插件或包的 Releases；确认宿主能力、平台和版本。
2. **已安装**：查看对应资源类型和作用域的 `list` 或 `inspect`。WorkrPi 还应确认实际运行的节点。
3. **已加载与可调用**：按宿主支持的协议查询会话资源。在支持的原生 RPC 上用 `get_resource_state` 对照 `loadedExtensions`、`loadedSkills` 和 `modelEffectiveTools`。用 `get_commands` 和 `list_package_commands` 查不同来源的命令。当前工具列表与 `docs` 反映当前 host，其他客户端的能力需另查。
4. **实际执行**：在正确作用域用最小安全输入调用，记录错误或结果。版本不同或工具重名时，检查提供方、工具描述和实际注册代码。
