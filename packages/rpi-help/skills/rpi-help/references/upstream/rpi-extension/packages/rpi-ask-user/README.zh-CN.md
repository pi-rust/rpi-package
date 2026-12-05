# rpi-ask-user

[English](README.md)

`ask_user` 在已连接的交互界面中向用户提问，等待输入并返回结构化答案。安装后在支持交互对话框的 rpi 会话中使用。

```sh
rpi install rpi-ask-user
```

Linux x86_64 musl 预构建包需要匹配的 musl 宿主、动态 musl 和 `libgcc_s`。Alpine 可通过 `apk add libgcc` 安装所需运行库。

## 提问和确认

有选项时打开选择器，无选项时打开输入编辑器。给模型工具传入以下批量参数，可以先选目标平台，再填写备注。

```json
{
  "context": "准备发布构建",
  "questions": [
    {
      "id": "target",
      "question": "构建哪个目标？",
      "options": [{"title":"Linux","description":"glibc"}, "Windows"]
    },
    {"id":"notes","question":"有哪些发布备注？","suggest":"填写需要告知用户的变更"}
  ]
}
```

- `type` 默认为 `question`。每个有效问题去除首尾空白后须有 1–500 个字符。单题可直接使用 `question`，批量 `questions` 接受 1–3 题并逐题显示。每题最多 20 个选项。
- `header` 和 `context` 可提供标题和背景。`allowMultiple` 和 `allowComment` 默认为 `false`。`allowFreeform` 默认在无选项时开启，有选项时关闭。`displayMode` 可用 `overlay` 或 `inline`，省略时由宿主决定。`suggest` 提供输入提示。
- 批量题可覆盖顶层的标题、背景、交互开关、显示方式、超时和提示。题目文本缺失时可用顶层 `question`。`options` 和 `id` 逐题设置，省略的 `id` 按顺序使用 `q1`、`q2` 和 `q3`。
- `timeout` 为每题独立的正整数秒数，从对话框打开起计。需要查资料或粘贴内容时省略它。到期会关闭对话框并使整个工具调用失败。批量调用成功完成后才返回答案数组。

需要明确确认时，使用固定的 Yes/No 选择器。确认对话框没有插件超时，宿主取消会结束调用。`summary` 为空时使用 `question`。

```json
{"type":"confirm","summary":"现在提交这份报告吗？"}
```

读取 `details.answers` 中的 `id`、`question`、`values`、`text` 和 `confirmed`。输入编辑器的 `confirmed` 为 `null`。选择器的第一个值忽略大小写等于 `Yes` 时，`confirmed` 为 `true`。普通选项按 `values` 和 `text` 判断。选择 `No` 仍会正常返回。没有交互界面时，工具返回 `ask_user requires an interactive UI`。

## 斜杠命令

```text
/ask_user 你的项目目录是什么？
/ask_user {"question":"选择目标平台","options":["Linux","Windows"]}
```

宿主需要支持命令选择器或编辑器。命令只显示批量参数中的第一题，并将提交值显示为命令消息。连续逐题提问和结构化答案通过工具入口提供。参见[入口和参数测试](src/lib.rs)。
