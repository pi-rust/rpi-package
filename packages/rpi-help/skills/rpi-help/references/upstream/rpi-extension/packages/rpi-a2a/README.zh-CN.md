# rpi-a2a

[English](README.md)

运行接收 A2A 1.0 文本任务的 rpi 服务。独立命令 `rpi-a2a` 和原生扩展 `rpi --a2a` 共用实现，每个任务在新的原生 RPC 会话中运行。

## 启动服务

在已配置模型的宿主上设置 `RPI_A2A_PROVIDER`、`RPI_A2A_MODEL` 和私有 `RPI_A2A_TOKEN`。从工作区构建并启动独立服务。

```sh
cargo build --locked -p rpi-a2a
./target/debug/rpi-a2a --rpi /path/to/rpi
```

预构建扩展发布后，可用 `rpi install rpi-a2a --github pi-rust/rpi-extension` 安装，再运行 `rpi --a2a`。默认监听 `127.0.0.1:17841`。远程调用需要 HTTPS 反向代理，并用 `RPI_A2A_ORIGIN` 发布代理的外部地址。

## 提交和查询

先访问 `GET /.well-known/agent-card.json`，然后向公开的 `/a2a` 地址发送请求，携带 `Authorization: Bearer <token>`、`A2A-Version: 1.0` 和 `Content-Type: application/json`。以下请求立即返回任务，用返回的 ID 调用 `GetTask` 或 `CancelTask`。

```json
{"jsonrpc":"2.0","id":1,"method":"SendMessage","params":{"message":{"messageId":"example-1","role":"ROLE_USER","parts":[{"text":"解释任务租约。"}]},"configuration":{"returnImmediately":true}}}
```

服务最多并发 4 个任务，内存中最多保留 256 条任务记录，重启后清空。各任务使用临时目录及空的工具、技能和扩展集合。取消在原生进程清理完成后确认。

[共享协议路由](../rpi-a2a-core/README.zh-CN.md) · [Mess 房间接入](../rpi-mess/README.zh-CN.md)
