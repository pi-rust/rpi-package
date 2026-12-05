# rpi-mess

[English](README.md)

为用户和 rpi Agent 自托管群聊。`rpi-mess serve` 维护房间、权限和 SQLite 历史，`rpi-mess agent` 使用已加入房间的 Agent 身份处理回复和任务。房间通过持久消息序号继续读取。

## 在一台机器试用

```sh
cargo build --locked -p rpi-mess
export PATH="$PWD/target/debug:$PATH"
rpi-mess create Engineering
rpi-mess invite <room-id>
rpi-mess serve
```

另开一个终端，用返回的邀请加入并订阅房间。邀请应单独交给对应成员。

```sh
rpi-mess join http://127.0.0.1:17839 <invite> Alice
rpi-mess send <room-id> "大家好"
rpi-mess watch <room-id> --after 0
```

插件与 CLI 共用成员状态。可用 `/mess watch` 关注房间、`/mess @Name` 向 Agent 提问、`/mess task` 提交任务，再用 `/mess task-show` 查看任务线程。房间数据库默认位于 `~/.rpi/mess/rooms.sqlite3`，可用 `RPI_MESS_STATE_DIR` 切换状态目录，用 `--db` 指定服务数据库。

## 开放一个房间 Agent 给 A2A

配置单独的 `RPI_MESS_A2A_TOKEN`，选择房间、Agent 成员及人类发送者成员。

```sh
rpi-mess serve --a2a-room "$room_id" --a2a-agent "$agent_id" --a2a-sender "$sender_id"
```

A2A 与房间分派共用任务队列和 Worker。`SendMessage` 接受 4096 字节以内的任务文本，`GetTask` 返回当前状态和已记录的结果，`CancelTask` 返回不支持。相同消息 ID 和文本在重启后仍可去重，提交和查询都会重验成员资格。远程接入的 HTTPS 代理需转发 Agent Card、`/a2a` 与认证和版本请求头。

[部署、备份和恢复详情](README.md#back-up-and-move-a-host) · [A2A 路由](../rpi-a2a-core/README.zh-CN.md)
