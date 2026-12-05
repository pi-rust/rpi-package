# 按任务查帮助

## rpi CLI、模型和故障排查

| 任务 | 优先资料 |
| --- | --- |
| 安装、更新、平台预编译产物 | [用户指南](upstream/pi-rust/docs/guides/user-guide.md) · [CLI 预编译分发](upstream/pi-rust/docs/distribution/prebuilt-cli.md) · [日常使用技能](upstream/rpi-skills/skills/rpi/rpi-usage/SKILL.md) |
| Provider、模型、自定义端点、认证和流式接入 | [嵌入手册的用户指南](upstream/pi-rust/docs/rpi-tool/user-guide.md) · [Provider 规范](upstream/pi-rust/docs/extensions/provider-integration.md) · [rpi-provider](upstream/rpi-extension/packages/rpi-provider/README.md) |
| TUI、终端、快捷键、会话恢复和压缩 | [内置文档索引](upstream/pi-rust/docs/rpi-tool/README.md) · [上下文压缩](upstream/pi-rust/docs/agent/context-compaction.md) · [核心文档索引](upstream/pi-rust/docs/README.md) |
| CLI Help、工具缺失、扩展加载或发布失败 | [资源管理技能](upstream/rpi-skills/skills/rpi/rpi-resource-management/SKILL.md) · [调试指南](upstream/pi-rust/docs/debugging/rust-debugging.md) · [扩展分发](upstream/rpi-extension/docs/prebuilt-distribution.md) |
| 原生 JSONL RPC、远程 TUI、共享 Host、持久任务恢复 | [资源选择 RPC](upstream/pi-rust/docs/resource-selection-rpc.md) · [远程模式](upstream/pi-rust/docs/remote/user-guide.md) · [核心文档索引](upstream/pi-rust/docs/README.md) |
| SDK、Agent 项目、Provider 和扩展开发 | [SDK 架构](upstream/pi-rust/docs/architecture/overview.md) · [Agent 项目结构](upstream/pi-rust/docs/agent/project-structure.md) · [扩展与 ABI](upstream/pi-rust/docs/extensions/authoring.md) · [扩展开发技能](upstream/rpi-skills/skills/rpi/rpi-extension-authoring/SKILL.md) |

## 资源、工具和发布

| 类型或任务 | 优先资料 |
| --- | --- |
| 原生资源快照与全局／项目作用域 | [本地资源管理](upstream/pi-rust/docs/local-resource-management.md) · [资源管理技能](upstream/rpi-skills/skills/rpi/rpi-resource-management/SKILL.md) |
| 会话选择、工具白名单和实际资源观测 | [资源选择 RPC](upstream/pi-rust/docs/resource-selection-rpc.md) · [会话资源技能](upstream/rpi-skills/skills/rpi/rpi-session-resources/SKILL.md) |
| Skill、Package 和扩展源码结构 | [资源编写技能](upstream/rpi-skills/skills/rpi/resource-authoring/SKILL.md) · [Work 原生资源开发](upstream/rpi-work/docs/guides/native-resource-authoring.md) |
| Agent Package ZIP、目录收录和安装 | [Package 发布技能](upstream/rpi-skills/skills/rpi/rpi-package-packaging/SKILL.md) · [官方 Package 仓库](upstream/rpi-package/README.md) |
| 原生扩展编写、打包、平台兼容和发布 | [扩展打包技能](upstream/rpi-skills/skills/rpi/rpi-extension-packaging/SKILL.md) · [扩展发布流程](upstream/rpi-extension/docs/github-releases.md) |
| rpi 自身发版与生态目录 | [核心发版流程](upstream/pi-rust/docs/maintaining/releasing.md) · [发版技能](upstream/rpi-skills/skills/rpi/rpi-release/SKILL.md) · [线上收录](https://rpi.bigfisharc.cn/submit.html) |
| Web／HTTP、ACP、MCP、节点、Agent 通讯 | [工具与协议索引](TOOLS.md) · [扩展架构边界技能](upstream/rpi-skills/skills/rpi/rpi-architecture-boundaries/SKILL.md) |

原生 Extension 提供工具、命令、Provider、服务入口或宿主桥接。Skill 是模型可读的操作方法及配套资料。Agent Package 组合常驻指令、Skills、可选扩展和包命令。WorkrPi 桌面 Plugin 使用 `plugin.json` 和 TAR 分发界面贡献，可携带原生依赖。MCP Server 的工具从协议连接发现。先确认用户想安装的是哪种资源，再查相应的安装与验证命令。

## WorkrPi、节点和桌面插件

| 任务 | 优先资料 |
| --- | --- |
| 安装桌面、移动端，连接或管理节点 | [WorkrPi README](upstream/rpi-work/README.md) · [节点连接](upstream/rpi-work/docs/guides/node-connection.md) · [移动端说明](upstream/rpi-work/apps/work-mobile/README.md) · [无头节点](upstream/rpi-work/docs/guides/headless-node.md) |
| 会话、模型、交互对话、ACP 后端和连接 | [Work 文档导航](upstream/rpi-work/docs/README.md) · [会话交互](upstream/rpi-work/docs/guides/codex-interactions.md) · [ACP 后端](upstream/rpi-work/docs/guides/acp-backends.md) · [Provider 管理](upstream/rpi-work/docs/guides/provider-management.md) |
| Work 安装和选择 Package、Skill、Extension | [Work 原生资源](upstream/rpi-work/docs/guides/native-resource-authoring.md) · [精选 Package](upstream/rpi-work/docs/guides/curated-packages.md) · [官网资源桥接](upstream/rpi-work/docs/guides/portal-resources.md) |
| `rpi-work` 插件安装、升级、导入和开发 | [桌面插件规范](upstream/rpi-work/docs/guides/work-plugin-spec.md) · [官方插件发布规范](upstream/rpi-plugins/docs/PLUGIN_SPEC.md) · [WorkrPi 技能](upstream/rpi-skills/skills/rpi/workrpi/SKILL.md) |
| 插件清单、贡献点、原生依赖和已实现能力 | [插件仓库导航](upstream/rpi-plugins/README.md) · [所有插件 README 与 `plugin.json`](upstream/rpi-plugins/INDEX.md) |
| 共享 HTTP、内嵌服务、UI、节点所有权和架构 | [Work 架构](upstream/rpi-work/docs/architecture/overview.md) · [传输与连接](upstream/rpi-work/docs/architecture/transport.md) · [原生扩展与资源边界](upstream/rpi-work/docs/architecture/extensions.md) |

## 排障速查

1. 确认平台、当前客户端、实际宿主命令及版本。如果是远端会话，确认 rpi 和资源在哪个节点上运行。
2. 确认资源类型、版本和作用域。检查运行时选中的 Package 与资源观测中已加载的 extensions、Skills 和实际模型工具。
3. 将错误定位到下载与校验、安装、发现、加载、授权、会话选择、工具调用或结果处理阶段。根据现场输出选相应文档与最小检查。
4. 确认用户请求的是解释、操作指导或实际执行。优先使用单步、可回读结果的检查。
