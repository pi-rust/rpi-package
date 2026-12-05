---
name: rpi-usage
description: rpi 和 WorkrPi 实操入口。适用于首次启动、选择模型、调用技能、安装资源，以及判断应写 WorkrPi 桌面插件、pi-rust 原生扩展还是 Agent Package。
---

# 使用 rpi

## 启动、选择模型和使用技能

在要工作的项目目录运行 `rpi --version`。已有 Provider 配置时，用 `rpi auth check --provider PROVIDER` 检查凭据，用 `rpi --list-models` 查模型标识。需要配置凭据时按 Provider 的配置方式操作，交互登录入口为 `rpi auth login --provider PROVIDER`。将 `PROVIDER` 替换为实际 ID。

```sh
rpi
rpi -p "概述当前项目，列出程序入口和测试命令"
rpi --project-only
```

第一条启动交互会话，第二条执行一次请求并输出结果，第三条在排查资源重名时限制技能、提示模板和扩展的项目发现范围。交互会话可输入 `/skill:技能名`，再从补全中选择技能。使用 `rpi skill list --scope project` 查看通过原生命令安装的项目技能。排查实际发现结果时，在启动命令加 `--debug-system-prompt`，检查技能列表。

## 选择资源和发布格式

| 我要做什么 | 先写什么 | 如何安装或试用 |
| --- | --- | --- |
| 给助手一份操作指南 | `SKILL.md` 和引用文件 | `rpi skill install NAME --path DIR --scope project` |
| 在 WorkrPi 桌面加入口、面板或设置 | `plugin.json` 和可选资源 | 导入根目录含 `plugin.json` 的 ustar TAR，或用 `rpi-work install ./plugin.tar` |
| 给 pi-rust 增加模型工具、命令或事件处理 | 用 `rpi-plugin-sdk` 编写 Rust `cdylib` | `rpi dev` 本地调试，发布时提供各平台归档和 `rpi-extension.json` |
| 分发一套技能、指令、命令和可选原生扩展 | `rpi-package.json` 和包内资源 | 从解包目录安装本地快照。发布时提供 ZIP 和 `release.json`，通过 `rpi package install NAME --manifest URL` 安装 |

## 顺着任务读取下一步

下列指南随 `rpi` 领域包提供。若只安装了本技能，可按下列路径中的技能名在仓库或发布索引中找到对应指南。

- 安装、更新和核对实际加载路径，见 [原生资源管理](../rpi-resource-management/SKILL.md)。精确配置 JSONL RPC 会话，见 [会话资源](../rpi-session-resources/SKILL.md)。
- 编写和打包 WorkrPi 桌面插件，见 [WorkrPi 桌面插件](../workrpi/SKILL.md)。
- 编写和本地验证 Rust 原生扩展，见 [扩展开发](../rpi-extension-authoring/SKILL.md)。交给 CI 分平台发布，见 [扩展打包](../rpi-extension-packaging/SKILL.md)。
- 将指令、技能和工具配成可安装的 Agent，见 [Package 打包](../rpi-package-packaging/SKILL.md)。

[pi-rust 用户指南](https://github.com/bigfish1913/pi-rust/blob/main/docs/guides/user-guide.md)
