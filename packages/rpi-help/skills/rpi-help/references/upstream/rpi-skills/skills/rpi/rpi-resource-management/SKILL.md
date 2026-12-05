---
name: rpi-resource-management
description: 安装、检查和更新 pi-rust 的原生 Skill、Extension 或 Package。适用于项目与全局作用域、发布清单安装、本地快照更新，以及排查已安装资源在会话中不可见的问题。
---

# 管理 rpi 原生资源

先用 `rpi --version` 和对应子命令的 `--help` 核对宿主支持的命令。在目标项目目录执行项目作用域命令，并确认这是会话使用的工作目录。用 `rpi --resource-capabilities` 核对客户端可用的管理接口。

## 按来源选择入口

| 手上的资源 | 入口 |
| --- | --- |
| 含 `SKILL.md` 的本地目录 | `rpi skill install NAME --path PATH --scope project` |
| 已构建的原生扩展 | `rpi extension install NAME --path PATH --scope project` |
| 已解包的本地 Agent Package | `rpi package install NAME --path PATH --scope project` |
| 已发布的 Agent Package 清单 | `rpi package install NAME --manifest URL`，安装到全局 |
| 需要编译的 Rust 扩展源码 | `rpi package link --path PATH --package CARGO_CRATE` 或 `rpi install --path PATH`，按项目链接或本地构建场景选用 |

替换示例中的名称、路径和 URL。全局本地快照使用 `--scope global`。本地快照安装直接复制已有资源。以 `rpi package link` 编译的项目扩展有独立的链接管理入口。

## 核对安装和使用结果

1. 用对应资源种类的 `list --scope project` 或 `list --scope global` 确认登记范围。用 `inspect NAME --scope …` 核对版本、文件摘要和可选路径。
2. 同名资源在两个作用域可能各有一份。更新前检查目标的作用域和来源。本地来源用 `update NAME --path PATH --scope …`。从自定义清单安装的 Package 更新时再次给出 `--manifest URL`。
3. 新建会话时选择实际需要的资源。使用精确 RPC 启动的会话可通过 `get_resource_state` 核对已加载路径与模型可用工具。检查技能是否被隐藏、`read` 是否启用、扩展工具是否在有效列表中。
4. 事务中断时先读回管理命令的诊断。仅对同一作用域中的未完成快照事务运行 `rpi package recover --scope …`。资源被占用时先确认对应会话的状态和操作范围。

[pi-rust 原生资源管理文档](https://github.com/bigfish1913/pi-rust/blob/main/docs/local-resource-management.md)
