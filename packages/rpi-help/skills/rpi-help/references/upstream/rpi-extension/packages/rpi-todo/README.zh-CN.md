# rpi-todo

[English](README.md)

通过 `todo` 维护当前会话分支的待办。`/todos` 会在交互会话显示同一状态。工具支持 `list`、`add`、`update`、`toggle` 和 `clear`。

## 查找和更新一项

```json
{"action":"list","includeDone":true}
{"action":"add","text":"确认安装说明适用于当前发布"}
{"action":"update","id":0,"status":"in_progress"}
{"action":"update","id":0,"status":"completed"}
```

首个 ID 为 `0`。更新和切换状态时使用工具实际返回的 `id`。整体进度可从结果的 `details` 获取，`list` 默认省略已完成条目。

变更在宿主确认写入 `todo-state` 条目后才生效。恢复只读取当前分支最新的待办快照。写入回执缺失或快照恢复失败时，重新加载会话可恢复明确的状态。

[工具和分支恢复实现](src/lib.rs)
