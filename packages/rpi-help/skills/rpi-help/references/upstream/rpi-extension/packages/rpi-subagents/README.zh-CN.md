# rpi-subagents

[English](README.md)

`delegate_task` 通过宿主的 `IndependentRun` 创建内存子会话。子会话沿用当前模型绑定、工作目录和工具，调用者需要在 `task` 里提供完整任务上下文。

## 委派一个任务

```json
{"role":"reviewer","task":"只读检查 packages/rpi-stdio 的 README 和 src，列出可证实的文档偏差","maxTurns":8,"timeoutSeconds":180}
```

`role` 用于显示，权限由宿主决定。子会话共享文件和扩展状态。并行写入前要划分互不重叠的文件，子会话不能继续委派。

运行中输出累计文本快照，调用方应替换上一份进度。最终结果为 `rpi-delegation` JSON 报告。检查 `turnLimited` 字段，并按任务验收标准核验结果。

```sh
cargo test --locked -p rpi-subagents
```
