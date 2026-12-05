# rpi-acp

[English](README.md)

通过 ACP v1 在 Zed、Open WebUI Computer 等客户端中使用原生 `rpi` Agent。客户端通过标准输入和输出发送 JSON-RPC。每个会话在客户端指定的工作目录中启动一个 `rpi --mode rpc` 子进程。

## 安装与接入

先在启动客户端的环境中配置好 `rpi` 的模型、供应商和凭据，再安装扩展。

```bash
rpi install rpi-acp
```

在 Zed 的 `settings.json` 中注册自定义 Agent，然后从 Agent Panel 新建对话。若 `rpi` 不在 `PATH` 中，将 `command` 改为可执行文件的绝对路径。

```json
{
  "agent_servers": {
    "rpi": { "type": "custom", "command": "rpi", "args": ["--acp"] }
  }
}
```

Computer 也可用同样的命令和参数启动 Agent。容器内需要能访问项目目录、扩展、模型配置及可写的会话目录。客户端提交的 `cwd` 必须是 Agent 进程可见的现有绝对路径。

也可以从仓库根目录构建独立桥接程序，将客户端的 `command` 指向构建产物，`args` 设为空数组。通过 `RPI_BIN` 指定用于启动会话的原生 `rpi`。

```bash
cargo build --locked --release -p rpi-acp --bin rpi-acp-bridge
rpi-acp-bridge --setup
```

## 对话和会话恢复

- 客户端可接收文本、思考内容、工具进度、文件差异和计划更新。模型、思考级别和 `/compact` 取决于原生宿主能力。兼容宿主支持有大小限制的 PNG/JPEG 提示输入。
- 权限请求由客户端展示。普通提问需要客户端支持 ACP 表单式 Elicitation 或兼容的私有提问扩展。两者均缺失时会取消提问。
- 默认会话目录为 `~/.rpi/agent/acp/sessions`。用 `RPI_ACP_SESSION_DIR` 指定其他绝对路径。备份时保留原生 JSONL 文件和同目录、同原始文件名的 `.progress.jsonl` 配套文件。
- `session/list` 每页最多返回 50 条会话摘要。只要返回 `nextCursor` 就继续请求，即使该页为空。游标限当前连接使用，继续请求时保持 `cwd` 筛选条件一致。
- `session/load` 恢复并回放当前分支。客户端已经持有记录时，可用 `session/resume` 恢复上下文。`session/close` 释放会话进程并保留记录。加载会校验历史并限制扫描和回放的大小。
- 客户端可按会话提供 stdio 或 Streamable HTTP MCP 工具。非空配置需要宿主支持原生外部工具接口，重新启动后恢复会话时需要重新提交配置和凭据。一个会话最多配置 16 个 MCP 服务。

## 参考

- [客户端配置](README.md#configure-zed)及 [Computer 部署](README.md#configure-computer-native-acp)
- [会话保存和回放限制](README.md#session-persistence)、[会话发现](README.md#discovering-saved-sessions)及 [MCP 配置](README.md#client-provided-mcp-tools-stdio-and-streamable-http)
- [客户端能力](README.md#capabilities-and-limitations)、[提问](README.md#questions-and-acp-elicitation)及[连接排查](README.md#diagnosing-a-failed-connection)
