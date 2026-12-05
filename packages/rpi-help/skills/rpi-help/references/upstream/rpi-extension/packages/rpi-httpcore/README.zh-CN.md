# rpi-httpcore

[English](README.md)

`rpi-extcore` 的 HTTP/SSE 适配器。可运行独立 API 服务，也可将 Axum 路由嵌入 Rust 应用。[rpi-http 插件](../rpi-http/README.zh-CN.md)和 [Web 工作区](../rpi-web/README.zh-CN.md)使用同一套 API。

## 启动 API 服务

准备兼容的原生 `rpi`，从仓库根目录运行。终端打印实际监听地址。默认监听 `127.0.0.1:3030`。独立 API 服务的 `/` 和 `/assets/*` 返回 404。

```bash
cargo run --locked -p rpi-httpcore -- \
  --project /path/to/project --rpi-bin /path/to/rpi --port 3030
```

默认未设置访问口令时，可另开终端用以下命令查询认证状态和能力。启用访问口令后，先登录再请求受保护的端点。

```bash
curl -fsS http://127.0.0.1:3030/api/v1/auth
curl -fsS http://127.0.0.1:3030/api/v1/capabilities
```

用 `--config ./http.json` 显式加载配置。`project`、`rpiBin`、`sessionDir` 和 `registry` 等相对路径以配置文件所在目录为基准。单独的可执行文件名按 `PATH` 查找。命令行参数覆盖 JSON，其中 `--port 0` 让系统分配端口。可通过 `sessionTimeoutSeconds` 在空闲时释放原生宿主并保留已保存会话，设为 `0` 可关闭超时。

## 认证和事件流

- `RPI_HTTP_PASSWORD` 设置访问口令，`RPI_HTTP_ALLOWED_HOSTS` 设置允许的 Host。主变量未设置时兼容对应的 `RPI_WEB_*` 变量。Host 清单写域名或 IP 与端口。远程部署使用 HTTPS，并保留代理转发的 Host 和协议。
- 向 `POST /api/v1/auth` 提交登录 JSON，保存返回的 cookie。POST 和 DELETE 请求带上 `X-Rpi-Web: 1`。模型凭据由原生宿主读取。
- 通过 `/api/v1/projects` 和 `/api/v1/sessions` 访问项目和会话。打开实时对话时先读取 `/api/v1/sessions/{id}/snapshot`，可用 `includeHistory=false` 延后诊断历史查询。应用 `events` 后请求同一会话的 `/events`，将 `lastSeq` 作为 `after`，并带上 `eventEpoch`。收到 `resync_required` 时从新快照恢复，带 `terminal: true` 时结束该宿主的恢复。
- 项目上传单文件上限为 20 MiB，下载上限为 40 MiB。文件访问受项目范围限制。默认同时接受 64 个进行中的 API 操作，超出时返回 HTTP 429。每个注册表文件只使用一个后端写入方。

## 嵌入 Rust 应用

已有 `Arc<Service>` 时，用 `rpi_routes(core, &config, shutdown_receiver)` 创建路由。将实际绑定的端口写入 `config`，供 Host 校验使用。需要库管理监听器和核心实例时，使用 `serve_until` 组合自有前端路由，或使用 `run` 启动仅提供 API 的服务。

- [配置及认证细节](README.md#standalone-service)、[事件恢复协议](README.md#authentication-and-compatibility)及[嵌入与关闭](README.md#embed-the-api)
- [项目上传](README.md#project-uploads)、[下载](README.md#project-file-downloads)及[消息分页](README.md#optional-paginated-message-queries)
