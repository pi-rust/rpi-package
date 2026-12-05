# rpi-permission-gate

[English](README.md)

在 `bash`、`write` 和 `edit` 调用执行之前，通过宿主确认对话框请求用户同意。用户拒绝时，宿主会拦截本次调用。

## 启用

```sh
rpi install rpi-permission-gate
rpi --permission-gate
RPI_PERMISSION_GATE=1 rpi
```

扩展默认关闭。交互式终端可直接显示确认框。RPC 客户端启用时要能回答宿主发出的确认请求。`rpi-acp` 默认向子会话传入 `--permission-gate`。

`--bypass` 优先于启用开关，作用于本次进程和对应的 ACP 子会话。其他扩展的策略和普通问答仍按各自契约运行。

[插件入口](src/lib.rs) · [ACP 配置](../rpi-acp/README.zh-CN.md)
