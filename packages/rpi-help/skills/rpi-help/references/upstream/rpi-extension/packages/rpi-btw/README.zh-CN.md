# rpi-btw

[English](README.md)

`/btw` 打开独立的旁路聊天区。回答支持 Markdown，旁路有自己的输入框和滚动历史。问答由宿主管理，保存在内存中，主会话可以继续运行。

## 安装与宿主要求

```sh
rpi update
rpi install rpi-btw
```

安装后重启 rpi。旁路聊天协议随 rpi 0.6.0 引入。宿主需要兼容当前插件构建，并提供 SideQuestion action 25，返回 `protocolVersion >= 2`。插件在请求前探测协议，并用同一个宿主所有者绑定发送探测和实际请求。`/btw help` 直接显示本地帮助。

## 使用方法

```text
/btw
/btw 这段设计对会话生命周期有什么假设？
/btw status
/btw hide
/btw show
/btw cancel
/btw new 解释一下资源的清理顺序
/btw clear
```

| 命令或按键 | 行为 |
| --- | --- |
| `/btw`、`/btw show` | 打开或恢复旁路聊天。新线程先显示空输入框。 |
| `/btw <问题>`、旁路输入框中的 Enter | 提问或追问。生成期间提交的问题依次排队。 |
| `PageUp`、`PageDown`、`Ctrl+Home`、`Ctrl+End` | 滚动或跳到开头、最新内容。阅读旧消息时，新输出会保留滚动位置。 |
| `/btw hide`、Esc | 隐藏聊天区，保留正在生成的请求。 |
| `/btw cancel`、旁路有焦点时的 `Ctrl+C` | 取消正在生成和排队的旁路问题，保留已完成的问答。 |
| `/btw new <问题>` | 取消并丢弃旧线程，开始新话题。 |
| `/btw clear` | 取消并清空线程、队列和视图。 |
| `/btw status` | 查看最新请求状态、排队数和完整的可用回答。 |

保留子命令按小写精确匹配，`new` 后用空白分隔问题。宽屏全屏模式下，右侧显示旁路，点击切换焦点，滚轮控制指针所在窗格。窄于 100 列或使用 `regular` 模式时，旁路占用整个视图。没有交互界面的宿主仍可查询状态。

## 上下文与限制

每次提交都采用当时生效的模型、提供商绑定和 thinking 设置，排队时就固定这些选项。新线程使用主会话最近已提交的用户和助手文本，最多 64 KiB。该片段在线程内固定。后续追问携带旁路中成功完成的问答。失败或取消时，界面仍可能显示已经生成的部分文本。旁路没有工具权限，回答留在旁路视图中。

- 问题去除首尾空白后为 1–20,000 UTF-8 字节。宿主默认请求超时为 120 秒。
- 单次回答最多 256 KiB 和 8,192 个文本增量。达到上限会使超限请求失败。
- 同一线程串行执行，最多排队八条。已完成历史同时受 16 轮和 1 MiB 文本限制，裁剪后显示 `recent history only`。
- 每个宿主最多保留 16 个所有者和八个运行或清理中的工作线程。取消后的工作线程退出前仍占执行名额。
- 主任务完成后，旁路可继续运行。切换或关闭会话、卸载或重新加载扩展时，宿主会清理旁路状态。

## 本地验证

```sh
cargo test -p rpi-btw
cargo build -p rpi-btw
```

插件测试覆盖命令解析、协议探测、请求绑定和排队反馈。宿主源码中可运行 `cargo test -p rpi-cli --lib side_questions`、`cargo test -p rpi-tui --lib scroll_view` 和 `cargo test -p rpi-extensions --lib side_questions`。动态库集成测试使用本地模拟提供商。将 `RPI_TEST_BTW_LIBRARY` 设为插件动态库的绝对路径，然后在宿主仓库运行 `cargo test -p rpi-cli --test btw_package`。库名分别为 `rpi_btw.dll`、`librpi_btw.so` 和 `librpi_btw.dylib`。参见[插件入口与测试](src/lib.rs)。
