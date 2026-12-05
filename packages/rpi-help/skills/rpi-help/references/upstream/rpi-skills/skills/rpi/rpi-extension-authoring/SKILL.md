---
name: rpi-extension-authoring
description: 使用 rpi-plugin-sdk 编写、调试和验证 pi-rust 原生 Rust 扩展。适用于 cdylib、插件 ABI、工具或命令注册、生命周期、rpi dev 本地调试和项目链接。
---

# 开发 pi-rust 原生扩展

## 从一个可运行的命令开始

复制 [hello-extension](examples/hello-extension/) 到独立目录。示例的 `Cargo.toml` 声明 `cdylib` 和 SDK 版本。`src/lib.rs` 用 `export_plugin!` 注册 `/hello-extension`，回调返回一段 JSON。开始自己写时，按目标宿主核对 SDK 版本，并为扩展 crate 和命令选用唯一名称。

在复制后的示例目录运行 `rpi dev-local --no-watch`，宿主会构建并加载扩展。在 TUI 输入 `/hello-extension`，应显示问候语。单独验证构建可运行 `cargo build`。用 JSONL RPC 验证时，启动 `rpi --mode rpc --local-only --extension PATH`，其中 `PATH` 指向生成的 `.dylib`、`.so` 或 `.dll`。发送 `{"type":"get_commands","id":"commands"}` 检查注册，再用 `{"type":"execute_command","id":"hello","command":"/hello-extension"}` 检查返回的 `data.text`。

## 扩展添加更多能力

1. 先确认宿主版本、目标平台和工作区锁定的 `rpi-plugin-sdk` 版本。扩展 crate 输出 `cdylib`，需要单独测试 Rust 模块时可同时保留 `rlib`。用 SDK 暴露的接口注册能力。业务逻辑尽量放在可用普通 Rust 测试覆盖的模块里。
2. 优先参考同一 SDK 版本的示例，使用 `export_plugin!` 导出 `rpi_plugin_register`。检查所需的宿主注册槽位，缺少必需能力时返回可诊断的错误。可选能力随宿主版本降级。按 SDK 契约分配和回收跨 ABI 的字符串、结果和状态。
3. 工具注册时核对名称、参数 schema 和动作结果。异步工具检查 `execute`、`poll`、`cancel`、`destroy` 的调用顺序，验证成功、失败和取消路径上的任务及句柄回收。测试同一扩展注册的命令、事件和工具各自的入口。
4. 在扩展目录运行 `rpi dev`，或在多 crate 工作区运行 `rpi dev --package CRATE`。排查同名注册时可使用 `rpi dev-local --package CRATE`。改代码后确认宿主加载了成功构建的新产物。Windows 上用 `rpi dev` 管理正在使用的 DLL。
5. 在目标工作区运行 `rpi package link --path /path/to/extension --package CRATE`，随后重新启动并触发真实工具或命令。保留宿主版本、平台、构建结果和注册证据。共享给其他平台时，按 [扩展打包指南](../rpi-extension-packaging/SKILL.md) 由 CI 生成按平台区分的库归档和 `rpi-extension.json`，再通过 Release 安装命令验收。

[pi-rust 扩展开发文档](https://github.com/bigfish1913/pi-rust/blob/main/docs/extensions/authoring.md) · [扩展仓库](https://github.com/pi-rust/rpi-extension)
