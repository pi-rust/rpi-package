# rpi-a2a-core

[English](README.md)

供 Rust 服务嵌入的 A2A 1.0 JSON-RPC 路由。传入 `AgentConfig` 与 `Arc<dyn TaskBackend>`，调用 `rpi_a2a_core::router` 得到可挂载的 Axum 路由。`AgentConfig::endpoint` 填写客户端可达的完整 `/a2a` 地址，支持 HTTPS 和回环 HTTP。

## 发现与方法

`GET /.well-known/agent-card.json` 公开 Agent Card。`POST /a2a` 使用配置的 Bearer 凭据，并要求 `A2A-Version: 1.0` 与 `Content-Type: application/json`。

| 方法 | 行为 |
| --- | --- |
| `SendMessage` | 收到用户文本后返回 `result.task`。默认最多等待 120 秒，设置 `configuration.returnImmediately: true` 会立即返回。 |
| `GetTask` | 用 `params.id` 查询状态和已有的文本产物。 |
| `CancelTask` | 交由后端处理，默认返回不支持。 |

后端负责执行、状态持久化、任务范围、消息 ID 去重和取消，嵌入方负责监听器、TLS 和关闭。路由限制请求体为 256 KiB，批量最多 16 个条目。当前入口处理单轮文本，查询用轮询。

```sh
cargo test --locked -p rpi-a2a-core
```

[独立后端](../rpi-a2a/README.zh-CN.md) · [Mess 持久任务后端](../rpi-mess/README.zh-CN.md)
