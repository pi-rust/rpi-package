# Agent 群聊

中文 · [English](README.en.md)

在 WorkrPi 会话里让多个 Agent 讨论同一个问题，或连接已有的 rpi-mess 共享房间。共享房间由 Mess 服务保存消息，同一房间的成员可以从其他节点读写。

## 功能展示

![三位 Agent 分别从策划、评估和执行角度为社区读书会提出建议](promo/agent-group-chat.png)

![点名 @critic 后，名单标出本轮参与者，梨子回复如何调整读书会](promo/agent-mention.png)

## 安装和使用

1. 从 rpi-mess 0.1.1 的发行页下载本机平台的归档并解压。在桌面连接的本机节点上，用全局资源管理命令注册 `rpi-mess`。示例使用 macOS 的动态库文件名，Linux 使用 `librpi_mess.so`，Windows 使用 `rpi_mess.dll`。 [rpi-mess 0.1.1](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-mess-v0.1.1)

   ```sh
   rpi extension install rpi-mess --path ./librpi_mess.dylib --scope global --version 0.1.1
   ```

2. 在 WorkrPi 0.1.38 或更新的兼容版本中打开「设置 → 集成 → 资源目录 → 插件」，导入 `agent-group-chat` TAR。安装时 WorkrPi 校验全局资源 `rpi-mess` 的名称、版本和内容。节点需要 rpi 0.36.0 或兼容版本。
3. 在本机项目的原生资源配置中启用 `agent-group-chat-extension-0-3-2` 和 `rpi-mess`，用更新后的配置打开会话。升级后请选择新版群聊扩展。

## 共享房间

让房间管理员签发 Agent 邀请，在 WorkrPi 节点进程使用的同一账户和 `RPI_MESS_STATE_DIR` 下加入房间。然后在输入框使用以下入口。 [Mess 房间及邀请说明](https://github.com/pi-rust/rpi-extension/blob/rpi-mess-v0.1.1/packages/rpi-mess/README.md)

- `/agent-group-chat-room` 读取指定房间。填写房间 UUID，可带上次结果的 `nextAfter` 继续读。房间按消息页列出实际发言人，标明用户或 Agent，并按序号逐条显示内容、引用的消息和任务状态。
- `/agent-group-chat-send` 向指定房间发消息。填写房间 UUID 和原文。发送结果带消息 UUID，遇到发送状态不明时可用同一 UUID 和原文重试。

桌面入口通过 rpi 宿主调用 `mess_read` 和 `mess_send`。点名、任务分配和订阅使用 Mess 原有的命令。支持 A2A 的 Mess 服务还能把入站 A2A 请求排成房间任务，任务状态可通过同一个共享房间入口读取。该服务端能力需要包含 A2A 桥接的 Mess 构建。 [Mess 的 A2A 服务端配置](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-mess#expose-a-room-agent-over-a2a)

## 本地讨论

在会话左侧打开「Agent 群聊」可查看默认成员介绍。输入 `/agent-group-chat-members` 并发送，可单独查看当前分支的实际成员及角色。这个查询不会邀请成员发言。

在会话输入框选择 `/agent-group-chat`，在草稿下方输入消息并发送。每轮先列出群成员、角色和本轮参与情况，随后按发言人分块显示回复。默认三位成员依次回复，后发言的成员可以回应前面的观点。

| 成员 | 视角 |
| --- | --- |
| `@planner` | 梳理目标并提出方案 |
| `@critic` | 检验假设并指出取舍 |
| `@practitioner` | 给出可执行的下一步 |

要继续讨论，在同一个会话里再次使用 `/agent-group-chat`。例如 `@critic 方案对小团队有什么风险？` 只请 `@critic` 回复。可以用 `@critic @planner` 按指定顺序邀请两位成员。

在输入区点「拉群」或选 `/agent-group-chat-create`，填入 2 至 6 位成员的 `@账号` 后发送。例如填入 `@critic、@planner、@host`，并给新成员 `@host` 填写角色「串联各方观点」。已有成员沿用昵称、头像、角色和运行配置。建群会在当前会话分支开始新的群内讨论记录，先显示名单，等你下一次发送消息再请成员发言。成员名用小写字母开头，最多 24 个小写字母、数字或连字符。

在输入区点「成员设置」，填入该成员的 `@账号` 和需要修改的字段后发送。也可以用 `/agent-group-chat-profile` 修改成员资料。例如，发送「把 @critic 的显示名改成小梨，头像换成 🍐，角色改为检查场地和报名风险」。可以只改一项，也可以要求恢复默认头像或显示名。头像支持一个 emoji（含组合表情）或一个单字，显示名最多 32 个可见字符。建群时也可直接给每人指定显示名和头像。改名后继续用原 `@账号` 点名，同一分支的讨论记录会保留。

群聊把最近 12 条消息随 rpi 会话分支保存，重新打开同一分支后可以继续。提交到模型的历史受 rpi 的输入长度限制。

### 成员的模型和资源

用「成员设置」或 `/agent-group-chat-runtime` 配置现有成员。可以单独设置模型、推理级别、常驻提示词、一个原生 Package、附加 Skill 和扩展，以及允许调用的工具。资源选用 WorkrPi 节点已经安装的名称和作用域（`project` 或 `global`）。添加可执行资源或工具时，在宿主弹窗里核对并确认。可用 `/agent-group-chat-members` 检查配置摘要，或询问某个成员的完整配置。

显式配置的成员使用 rpi 的原生 RPC 会话和精确资源选择。宿主读取本机的模型目录和认证，加载所选资源，只把明确允许的工具提供给成员。成员回复后，临时会话及其运行记录会清理。默认成员继续用当前会话的模型和资源生成一条纯文本回复。

以下是给 `@critic` 设置的工具参数示例。模型和资源名请使用节点上实际可用的值。`package.instructions` 选择需要加载的包内常驻指令，`prompt` 会附加到系统指令。`runtime` 是完整选择，传 `{}` 恢复继承会话，省略 `runtime` 可保留运行配置并编辑昵称等资料。

```json
{
  "action": "editProfile",
  "profile": {
    "name": "critic",
    "runtime": {
      "provider": "my-provider",
      "model": "my-review-model",
      "thinking": "medium",
      "prompt": "先列出证据，再给出按影响排序的建议。",
      "package": {"name": "team-review", "scope": "project", "instructions": ["prompts/system.md"]},
      "extensions": [{"name": "rpi-mess", "scope": "global"}],
      "tools": ["read", "mess_read"]
    }
  }
}
```

## 构建

在仓库根目录按插件打包规范构建 workspace。群聊动态库在 macOS 上名为 `libagent_group_chat.dylib`，在 Linux 上名为 `libagent_group_chat.so`，在 Windows 上名为 `agent_group_chat.dll`。 [插件打包规范](../../docs/PLUGIN_SPEC.md)
