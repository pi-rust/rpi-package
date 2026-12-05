# rpi-plugins

中文 · [English](README.en.md)

WorkrPi 桌面插件源码仓库。每个 `plugins/<name>/` 目录定义一个独立发行的插件。Rust 代码使用同一个 Cargo workspace，扩展入口和可复用逻辑分布在各自的 crate。

## 插件展示

### Agent 群聊

[![同一个问题，三个视角。WorkrPi 中三位 Agent 对社区读书会的实际回复](plugins/agent-group-chat/promo/agent-group-chat.png)](plugins/agent-group-chat/README.md)

[查看点名讨论和安装说明](plugins/agent-group-chat/README.md)

### Token 用量

[![WorkrPi 的 Token 用量面板显示用量趋势、缓存、费用和会话明细](plugins/token-usage/screenshots/token-overview.png)](plugins/token-usage/README.md)

[查看会话明细和安装说明](plugins/token-usage/README.md)

## 安装评审工作台

使用 WorkrPi 0.1.38 或更新的兼容版本安装发行包。[查看评审工作台实拍](plugins/review-workbench/README.md)

```sh
rpi-work install review-workbench
rpi-work update review-workbench
rpi-work remove review-workbench
```

官方 CDN 镜像发布后，可添加 `--source cdn` 使用。安装原生资源需要本机已安装 rpi，且同一数据目录当前可由 CLI 获取。也可以在桌面直接导入发行包。

1. 打开 [最新稳定发行](https://github.com/pi-rust/rpi-plugins/releases/latest)，下载评审工作台的 TAR 和对应的 `.sha256` 文件。
2. 在支持插件 TAR 导入的 WorkrPi 桌面打开「设置 → 集成 → 资源目录 → 插件」，选择下载的 TAR。核对预览中的 SHA-256 和随附的 `.sha256` 文件后确认安装。安装需要本机 rpi 节点就绪。
3. 在会话输入框选择 `/review-plan`。在本机项目的资源配置中还可选择评审 Package、Skill 和扩展。会话加载扩展后，`/review-checklist` 会显示一份代码评审清单。

安装将原生资源写入本机 rpi 全局目录。插件自身的界面贡献在桌面设备上生效。移除桌面注册后仍可在资源配置中选择已经安装的全局资源。

## 定时任务

`job-scheduler` 0.2.2 的桌面面板从窗口最左侧的时钟图标打开「定时任务」，支持新建、编辑、暂停、恢复、试跑和查看运行结果。桌面交付等待 WorkrPi 节点接入调度能力。[定时任务使用说明](plugins/job-scheduler/README.md)

前台 rpi 调度器可按 Cron、固定间隔或指定时间执行本地命令和提示词。[调度器使用说明](crates/rpi-cron/README.md)

[![rpi-cron 运行 git-status 任务成功，输出中保留退出码与 Git 文件状态](crates/rpi-cron/promo/cron-run.png)](crates/rpi-cron/README.md)

## WorkrPi 桌面移植

以下 10 个插件按 DSH Market 实用评分和 WorkrPi 主线能力选取。各插件目录的 `UPSTREAM.md` 记录原项目、评分和实际移植范围。[DSH Market 评分说明](https://github.com/2BingLing/dsh-market#评分体系)

| 插件 | 评分 | WorkrPi 实现 |
| --- | ---: | --- |
| [上下文用量](plugins/desktop-context/README.md) | 95 | 从当前会话实时读取上下文占用率 |
| [任务看板](plugins/desktop-taskboard/README.md) | 94 | `/work-tasks` 在项目内创建和移动待办、进行中、待验收、已完成的卡片 |
| [会话便签](plugins/desktop-notes/README.md) | 91 | `/work-note` 将当前会话最近的文字消息保存为 Markdown |
| [回复对比](plugins/desktop-agent-compare/README.md) | 90 | 调用当前模型并行执行两个独立版本，显示两份真实回复 |
| [Markdown 文件](plugins/desktop-markdown/README.md) | 90 | `/work-markdown` 读取项目文件大纲或新建文件，再从桌面文件面板编辑 |
| [Git 状态](plugins/desktop-git/README.md) | 88 | `/work-git` 读取当前仓库分支、改动统计和提交记录 |
| [会话成本](plugins/desktop-cost-meter/README.md) | 86 | `/work-cost` 汇总当前分支实际记录的 Token 和费用 |
| [会话搜索](plugins/desktop-session-search/README.md) | 84 | `/work-search` 按关键词检索当前会话主分支 |
| [Token 用量](plugins/desktop-usage-stats/README.md) | 82 | 从当前会话实时读取输入与输出 Token |
| [番茄钟](plugins/desktop-pomodoro/README.md) | 81 | `/work-focus` 将计时期限和完成轮数保存在项目里 |

上下文和 Token 用量使用桌面宿主的内置指标。其余插件从 WorkrPi 桌面的输入区按钮或斜杠菜单调用，使用 rpi 原生扩展操作当前项目和会话。使用 rpi 0.36.0 或兼容版本，在项目会话资源里启用对应的 `desktop-*-native`，然后创建新会话。普通查询和文件操作无需模型，回复对比使用当前模型执行两次。

看板、番茄钟和导出的便签写入当前项目的 `.rpi/desktop-plugins/`。会话搜索、便签与成本统计读取当前节点的原生 JSONL v4 会话记录。回复对比使用同一个模型的两种作答要求。Git 插件提供只读检查。看板和番茄钟通过桌面输入区操作，右侧页签提供使用说明。

## 开发

- [插件仓库与打包规范](docs/PLUGIN_SPEC.md)
- [评审工作台清单](plugins/review-workbench/plugin.json)
- [GitHub 构建流程](.github/workflows/build.yml)

使用 Rust 1.88 或更新版本和 Python 3.10 或更新版本。

```sh
cargo test --locked --workspace
cargo build --locked --release --workspace
```

[MIT 许可证](LICENSE)
