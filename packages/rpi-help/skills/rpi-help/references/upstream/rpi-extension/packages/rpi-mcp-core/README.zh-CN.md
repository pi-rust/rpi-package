# rpi-mcp-core

[English](README.md)

面向 Rust 嵌入方的 MCP 客户端。一个 `McpRuntime` 实例拥有连接、请求关联、取消、资源订阅和更新队列。不同实例各自拥有状态，需要共用连接时显式传递 `Arc<McpRuntime>`。

## 选择 API

- 从配置或 URL 接入时，用 `list`、`call` 或 `resources`，并传入指定 `scope` 与 `cwd` 的 `CoreRequestContext`。
- 在内存配置工具服务时，用 `ConfiguredStdio` 或 `ConfiguredHttp`，先发现目录再调用。
- 方法会阻塞，调用者提供 `Control` 来管理截止时间和取消。结束使用时关闭连接，释放此运行时拥有的资源。

原生插件用这一库调用 MCP 工具和资源。`rpi-extcore` 用同一库为指定会话注册 MCP 工具。Streamable HTTP 工具路径支持 POST 的 JSON 或事件流响应。

```sh
cargo test --locked -p rpi-mcp-core
```

[配置与代码示例](README.md#ownership-and-request-context) · [MCP 客户端扩展](../rpi-mcp-adapter/README.zh-CN.md)
