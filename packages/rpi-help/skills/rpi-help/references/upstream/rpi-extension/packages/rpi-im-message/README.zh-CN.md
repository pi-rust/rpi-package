# rpi-im-message

[English](README.md)

通过官方 WebSocket 长连接接收和发送飞书、Lark 或企业微信智能机器人消息。

## 配置和启动

按顺序查找绝对路径 `RPI_IM_CONFIG`、工作区 `.rpi/im.json`、`~/.rpi/agent/im.json`。在 `profiles` 中定义配置，使用 `defaultProfile` 选择默认项。

- 飞书使用 `provider: "feishu"`、`appId` 和 `appSecretEnv`。在应用后台启用机器人，通过长连接订阅 `im.message.receive_v1`，并授予消息权限。
- 企业微信使用 `provider: "wecom"`、`botId` 和 `botSecretEnv`。在管理后台启用智能机器人的长连接。每个机器人使用一条连接，重复连接可能顶掉已有连接。
- `allowChats` 最多接受 256 个会话标识，只过滤入站消息。`allowDirectChats: true` 可放行已确认的单聊。

```sh
rpi --im-message-server --im-profile feishu-main
```

无界面模式会保持进程运行，按 `Ctrl+C` 停止。也可用 `im_message_server` 的 `start` 启动，保存返回的 `id`。`list` 查看本进程实例，`status` 查看实例状态，`receive`、`send` 和 `stop` 使用该 `serverId`。

## 收发和自动回复

- `receive` 取出队列中最早的一条消息。队列默认最多保存 256 条，满时丢弃最旧的一条。`receive` 和 `send` 的等待时间默认 30 秒，可设为 1 至 300 秒。
- `send` 接受 `text`、`markdown` 和 `card`。飞书目标使用 `chat_id`，企业微信群聊使用 `chatid`，单聊使用 `userid`。省略目标时使用 `defaultConversationId`。发送等待超时后先核实投递状态再重试。
- 企业微信将 `text` 和 `markdown` 都作为 Markdown 发送，每条最多 20,480 字节，长文本最多拆为八条。单个序列化消息还受本地 1 MiB 上限约束。
- `autoReply` 默认关闭。开启后，符合条件的文本可触发 Agent 回复。`/new`、`/sessions` 和 `/session <ID>` 管理当前会话的上下文，选择保存在工作区 `.rpi/im-sessions.json`。
