# rpi-background-tasks

[English](README.md)

把开发服务器、文件监听器或耗时构建交给 `background`。工具启动进程后立即返回 job ID 和 PID，后续使用 `jobs` 查看状态、读输出或停止进程。

## 安装

```sh
rpi install rpi-background-tasks --github pi-rust/rpi-extension
```

## 启动和查看作业

以下是依次传给 `background` 和 `jobs` 的参数。将 `jobId` 换成实际返回值。

```json
{"command":"npm run dev","label":"dev server"}
{"action":"list"}
{"action":"tail","jobId":0,"lines":40}
{"action":"kill","jobId":0}
```

在交互式终端输入 `/jobs` 可打开当前会话的作业查看器。`jobs` 的 `list` 默认包含已结束的作业，传 `includeDone: false` 可只显示仍在运行的作业。

## 作业归属

作业归启动它的会话所有。ID 在进程内递增，首个可见作业的 ID 取决于同一宿主里已启动的作业。进程重启后应重新启动需要常驻的服务。输出读取使用有限缓存，长时间运行的作业应自行保留完整日志。

```sh
cargo test --locked -p rpi-background-tasks
```
