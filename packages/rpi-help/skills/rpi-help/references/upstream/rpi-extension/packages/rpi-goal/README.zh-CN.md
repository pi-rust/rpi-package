# rpi-goal

[English](README.md)

为当前会话分支设置一个可以验收的目标。每轮运行结算后，扩展会在目标仍有效时触发下一轮。目标状态随当前会话分支持久化。

## 启动和控制

```text
/goal 更新文档并通过链接检查
/goal turns 12
/goal time 30m
/goal status
/goal pause
/goal resume
```

可分别设置轮数、时间和累计 token 上限。对应命令传 `0` 会清除该上限。暂停时，支持 Abort 的宿主会中止当前运行，其他宿主在下一轮边界停止续跑。

模型通过 `goal_complete` 提交当前目标 ID 和验收证据，通过 `goal_blocked` 记录反复出现且需要外部介入的阻塞。已有外部唤醒来源时可用 `goal_wait` 暂停自动推进。普通助理文本不会关闭目标。

[命令实现](src/command.rs) · [目标工具](src/tools.rs)
