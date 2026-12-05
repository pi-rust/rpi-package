# 连接真实节点并聊天

在仓库根目录运行 `task desktop` 可检测 `rpi` 并打开本机工作区。使用布局样例时运行 `task desktop -- --sample`。连接已有节点时，在桌面设置中添加节点，或显式传入目标：

```sh
task desktop -- --connect http://127.0.0.1:13031
```

启动参数需要的登录密码通过 `RPI_WORK_PASSWORD` 提供。GPUI 任务会读取仓库根目录的 `.env.local`。设置和连接方式见 [节点连接](node-connection.md)。

### 选择运行方式

- `task`、`task dev`、`task dev:desktop` 和 `task desktop` 都启动 GPUI。桌面可管理本机工作区，或以客户端访问另一个节点。
- `rpi-work serve` 启动独立的前台 Work 节点服务，可供已有客户端访问。启动和关闭步骤见 [无头节点指南](headless-node.md)。
- `task node` 启动独立的上游 `rpi-http`，默认使用 `13030`。它使用自己的节点和数据边界。

### 查看运行状态

从项目里新建会话，输入消息后发送。节点接受请求、开始输出与结算是不同阶段。网络断开时客户端会尝试恢复事件订阅并校准快照；写请求结果不明确时，应先查看状态或核对回执。操作细节见 [交互指南](codex-interactions.md)，事件和回执的边界见 [实时协议](../architecture/realtime.md)。

### 本地复验

使用 [测试入口](../../tests/README.md) 中的 Rust 工作区测试、桌面测试或移动端节点 fixture。隔离 fixture 可验证认证、事件与回执，无需调用真实模型。
