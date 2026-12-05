# rpi-extcore

[English](README.md)

供 Rust 协议适配器使用的共享运行库，负责原生 RPC 连接、运行与取消、会话快照和事件回放、项目文件和 Git 操作。HTTP 和 ACP 适配器通过它调用原生 `rpi`。会话记录由原生宿主持有。

## 接入 Rust 应用

使用 Rust 1.88 或更新版本。部署时准备兼容的 `rpi --mode rpc` 可执行文件和原生模型配置。

```bash
cargo add rpi-extcore@0.2
cargo add tokio@1 --features macros,rt-multi-thread
```

用 `BackendConfig` 配置 `project`、`rpi_bin`、`registry` 以及可选的 `session_dir`。同一后端的适配器共享一个 `Arc<Service>`。程序关闭时等待 `Service::shutdown()` 完成。以下代码使用默认配置读取项目列表。

```rust
use rpi_extcore::service::{self, BackendConfig, Service};

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error + Send + Sync>> {
    let core = Service::new(BackendConfig::default())?;
    let projects = service::list_projects(&core).await;
    println!("{projects}");
    core.shutdown().await;
    Ok(())
}
```

## 会话和事件

- `HostSession::begin_prompt` 建立事件订阅、取得运行租约并提交提示。原生 `agent_settled` 提供最终运行结果。兼容宿主还可用 `begin_compaction` 触发上下文压缩。
- `service::snapshot_with_options` 读取有界消息页，默认 80 条，范围为 1 到 400 条。`include_history: Some(false)` 可延后诊断历史查询。先应用快照及其 `events`，再以同一 `eventEpoch` 从 `lastSeq` 之后接收事件。
- 每个会话的回放缓存最多保留 512 条事件和 8 MiB 事件数据。遇到回放缺口或宿主更换时重新获取快照。 SSE 订阅共享回放负载，在读取时逐条生成事件。尚未读取的引用会保留到事件被读取或订阅断开。每份注册表只使用一个写入方。连接到同一 `Service` 的客户端才能共享实时会话状态。
- `session_catalog` 可按显式记录根目录分批发现已保存会话。它读取并校验原生 v4 文件头。快照、已保存会话回放和运行计时各有独立的查询限制。
- 支持按会话接入 stdio 和 Streamable HTTP MCP 工具。需要原生宿主声明外部工具相关命令和事件。会话负责工具发现、调用取消和资源清理。

## 参考

- [依赖与复用示例](README.md#reuse)、[模块](README.md#modules)及[架构与数据归属](../../docs/architecture/extension-core.md)
- [事件回放限制](README.md#projected-event-replay-limits)、[会话发现](README.md#read-only-session-discovery)及[历史回放](README.md#bounded-active-branch-replay-preparation)
- [原生启动与清理](README.md#native-startup-failure-and-cleanup-ownership)、[会话 MCP 工具](README.md#session-owned-mcp-tools-stdio-and-streamable-http)及[归档与删除](README.md#session-archival-and-permanent-deletion)
