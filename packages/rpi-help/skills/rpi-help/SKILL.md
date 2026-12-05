---
name: rpi-help
description: 处理 rpi、原生扩展、Agent Package、Skill、WorkrPi 桌面插件和节点的使用、开发、兼容性与排障问题，查找官方文档、工具和源码。
---

按以下入口查资料。路径以本文件所在目录为基准。

| 问题 | 先读 |
| --- | --- |
| rpi 安装、模型、配置、CLI、TUI、内置工具、调试 | `references/HELP.md` 的 CLI 章节和宿主 `docs` 工具 |
| 资源发现、安装、更新、全局与项目作用域、会话工具白名单 | `references/HELP.md` 的资源章节 |
| 工具、斜杠菜单、原生扩展、MCP、Provider、Web、ACP | `references/TOOLS.md`，再查扩展 README 或源码 |
| Skill 与 Agent Package 编写、打包、安装、发布和目录收录 | `references/HELP.md` 的资源与发布章节 |
| WorkrPi 桌面、手机、扫码、节点、桌面插件开发与安装 | `references/HELP.md` 的 WorkrPi 和插件章节 |
| 源码位置、相关仓库、全部文档或技能 | `references/SOURCES.md`，再打开对应上游快照的 `INDEX.md` |

引用快照中的相对链接时，优先打开同目录的本地文件。若目标是源码、图片或归档之外的附件，按 `references/SOURCES.md` 的仓库和提交，在公开 GitHub 上打开同一个仓库相对路径。用本机 `--help`、对应版本的 Release 和会话观测结果区分版本及能力。只读相关小节，避免把整套语料加进会话上下文。
