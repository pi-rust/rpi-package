# rpi-optchat

[English](README.md)

OptChat 为 rpi 会话分支保存用户和助手文本、工具活动以及手工笔记。摘要用于定位条目，可通过 `zoom` 分页读取保存的文本，通过 `search` 查找关键词。

```sh
rpi install rpi-optchat
```

宿主的 `GetSessionBranch` 需要确认 `filtered: true`，并支持通过 `AppendEntry` 保存 `customType` 和 `data`。工具活动的捕获依赖宿主在当前运行模式下派发工具事件。参见[宿主要求](HOST-REQUIREMENTS.md)。

## 查看与查找

```text
/optchat
/optchat note 构建失败发生在链接阶段
/optchat view 30
/optchat search 链接阶段
/optchat zoom 0
```

裸命令显示条目和摘要统计。`view` 默认显示 40 行，可指定 1–500 行。`view all` 最多返回 30,000 字节。`zoom` 的实际 `id` 可从摘要或搜索结果取得。`n` 默认为 `1`，打开一条消息。若指定更大的二次幂，`id` 须为 `n` 的倍数，并指向实际存在的块，返回该块的两个子块。

模型可调用 `zoom`、`search`。单条 `zoom` 默认每页最多 25,000 个字符，可用 `offset` 和 `limit` 分页。搜索不区分大小写，从新到旧最多返回 20 条，用结果中的 `id` 作为下一次的 `before`。

```json
{"text":"链接阶段","before":42}
```

## 导入与跨会话记忆

```text
/optchat import notes/build-log.md --format text
/optchat profile build-notes
/optchat recall 链接阶段
/optchat attach build-notes
```

支持 Claude Code、ChatGPT、通用 JSONL 和纯文本。省略 `--format` 时自动探测。相对路径从会话项目解析，命令按空白分词，示例中的路径应避免空格。输入文件最多 4 MiB，每次最多导入 2,000 条。导入会写入历史记录。

新捕获的条目会镜像到 `.rpi/optchat/<profile>.jsonl`。`profile` 选择新条目写入的位置，`recall` 查询该配置的文件，`attach` 把指定配置中的条目复制到当前分支。读取采用文件锁，拒绝超过 64 MiB 的配置文件，并保留按 ID 排序后最高的 5,000 个去重条目。`recall` 从该窗口返回最多 20 个匹配。

## 配置与限制

| 设置 | 用途 |
| --- | --- |
| `RPI_OPTCHAT_PROFILE` | 分支尚未保存配置名时使用，默认 `default`。 |
| `RPI_OPTCHAT_STORE_DIR` | 指定配置文件目录。相对路径从会话项目解析。 |
| `RPI_OPTCHAT_COMPACT` | 用 `auto`、`on`、`yes`、`1` 或 `true` 启用启动时的模型压缩默认值。会话保存的设置优先。 |
| `RPI_OPTCHAT_COMPACT_TIMEOUT` | 每次压缩调用等待 1–600 秒，默认 60 秒，无效值也用默认值。 |
| `RPI_OPTCHAT_RPI_BIN` | 指定压缩子进程的 rpi 可执行文件。 |
| `RPI_OPTCHAT_DEBUG=1` | 在标准错误中显示捕获和生命周期诊断。 |

摘要默认从原文抽取，每行最多 512 字节。`/optchat fit` 尽量合并摘要。`/optchat compact on` 开启子模型改写，失败时保留抽取式摘要，`/optchat compact off` 可关闭。改写会把用于摘要的内容发送给当前会话绑定的提供商。

一条持久化消息最多保存 100,000 UTF-8 字节。会话记忆窗口最多 20,000 条，裁剪旧条目后 ID 仍保持稳定。自动捕获以尽力保存的方式运行，宿主拒绝写入时，本次条目也不会进入内存窗口。`cargo test -p rpi-optchat` 覆盖分页、稳定 ID、配置存储及宿主 ABI。参见[宿主测试](tests/host.rs)。
