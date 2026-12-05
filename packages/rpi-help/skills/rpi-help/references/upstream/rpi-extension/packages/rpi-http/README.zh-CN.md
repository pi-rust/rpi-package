# rpi-http

[English](README.md)

用 `rpi --http` 启动仅提供 API 的 HTTP/SSE 服务。客户端通过 `/api/v1` 访问项目、会话、命令、快照和事件流。协议和配置由 [rpi-httpcore](../rpi-httpcore/README.zh-CN.md) 提供。需要浏览器工作区时，使用 [rpi-web](../rpi-web/README.zh-CN.md)。

## 安装与启动

配置原生 `rpi` 的模型和凭据，然后安装并启动插件。

```bash
rpi install rpi-http
rpi --http --bind 127.0.0.1 --port 3030
```

使用 `--http=CONFIG` 选择 JSON 配置文件。配置内的相对路径以配置文件所在目录为基准，命令行的 `--bind` 和 `--port` 可覆盖监听设置。用 `--port 0` 时，以终端打印的实际监听地址为准。

```bash
rpi --http=./http.json --port 3031
rpi --http=help
curl -fsS http://127.0.0.1:3031/api/v1/auth
```

也可从仓库根目录运行独立服务。`--project` 选择项目目录，`--rpi-bin` 指定原生宿主。

```bash
cargo run --locked -p rpi-http --bin rpi-http-service -- \
  --project /path/to/project --rpi-bin /path/to/rpi --port 3030
```

## 访问和运行边界

- 用 `RPI_HTTP_PASSWORD` 设置访问口令，用 `RPI_HTTP_ALLOWED_HOSTS` 设置接入域名或 IP 与端口。兼容同用途的 `RPI_WEB_*` 变量。远程访问应经 HTTPS，并保留反向代理中的 Host 信息。
- `--http` 与 `--webserver`、`--web`、`--server`、`--webui`、`--acp` 和 `--mcp` 互斥。插件占用宿主的 stdio 生命周期，宿主关闭时等待服务停止。
- 服务维护自己的实时会话和原生子进程。加载插件的 Agent 会话独立运行。多个客户端要共享实时会话时，需要连接同一个服务实例。每个注册表文件只使用一个写入方。

## 参考

- [完整配置](../rpi-httpcore/README.md#standalone-service)及 [HTTP 认证与 SSE](../rpi-httpcore/README.md#authentication-and-compatibility)
- [插件生命周期](README.md#lifecycle-and-abi)及[原生冒烟测试](README.md#verification)
