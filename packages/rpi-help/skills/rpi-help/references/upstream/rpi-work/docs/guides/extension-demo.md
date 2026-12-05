# 真实原生扩展与实时 UI Demo

> 以下浏览器部分记录旧 Dioxus 流程。原生扩展验证命令仍可单独运行。

这是开发验证入口，使用**实际安装的 rpi、实际编译安装的 cdylib、真实工具执行与 RPC 事件、真实 Dioxus 组件**。只有模型响应是本地固定 fixture，不调用外部模型，不使用用户模型凭据。

## 已验证与未实现

本机实测：Windows x64，`rpi 0.11.0`，发布版 `rpi-plugin-sdk =0.8.3`（ABI 4）。其他平台有动态库文件名适配，但本轮未实机验证。

| 能力 | 结果与范围 |
| --- | --- |
| 原生扩展安装 | 真实 `rpi package link --locked`，写入隔离项目的 registry 与 DLL，并记录产物 SHA-256 |
| 原生扩展加载 | 新建真实 RPC 宿主，查询工具/命令目录并调用 DLL 注册的 `work-demo-status` |
| 工具执行 | 本地 provider fixture 请求 `work_demo_counter`，真实宿主驱动 execute/poll/destroy；连续两轮从 0 增至 8 |
| 实时进度 | 每轮有 3 个真实 `tool_execution_update`，随后真实 `tool_execution_end` 和运行结算 |
| 实时 UI | 开发适配器将该工具事件映射为受限 UI 数据，Dioxus 实时挂载/更新生产 `UiWidgets` 渲染器 |
| UI 与 Agent 独立 | 隐藏 UI 不取消执行，恢复显示后读取最新进度；并发运行请求拒绝 |
| 卸载 | 结束宿主后 `rpi package unlink`，再启动新宿主，确认工具已消失 |
| 正式产品扩展管理 | **尚未接入** `WorkspaceClient` 的通用安装/加载/会话 applied 协议 |
| 正式产品通用 live UI | **尚未接入** contribution 协商、任意扩展发现和正式插槽生命周期 |
| 远程 HTTP 节点 / 真实外部模型 | 本轮未验证；Demo 不是 rpi-http，不调用外部付费模型 |

不能把此 Demo 的成功描述成“正式应用已经支持任意插件安装及动态 UI”。它证明真实宿主能力和最小受控展示链路可行。

## 目录

- [`examples/extension-demo/`](../../examples/extension-demo)：独立 Cargo workspace，真实 `cdylib` 与锁文件，不依赖邻接仓库。
- [`tools/dev/extension-demo.mjs`](../../tools/dev/extension-demo.mjs)：隔离安装、RPC 驱动、本地模型 fixture、loopback 开发适配器与清理。
- [`tests/harness/ui-modules/src/extension_demo.rs`](https://github.com/pi-rust/rpi-work/blob/8c57933a73c5313ddca618ff1a93eec6fc34d695/tests/harness/ui-modules/src/extension_demo.rs)：测试专用 Dioxus 页面。
- [`apps/work-app/src/features/extensions/mod.rs`](https://github.com/pi-rust/rpi-work/blob/8c57933a73c5313ddca618ff1a93eec6fc34d695/apps/work-ui/src/features/extensions/mod.rs)：复用的宿主纯数据 widget 渲染器。
- [`tests/modules/verify-extension-demo.cjs`](https://github.com/pi-rust/rpi-work/blob/8c57933a73c5313ddca618ff1a93eec6fc34d695/tests/modules/verify-extension-demo.cjs)：实际宿主 + DLL + 浏览器回归，不是模拟工具事件的 fixture。

链路如下：

```text
本地固定 provider 响应（只替代模型生成）
    → 真实 rpi Agent loop
    → 真实 DLL work_demo_counter
    → tool_execution_update / end（RPC JSONL）
    → Demo adapter（校验工具名、调用 ID 和计数边界）
    → token 保护的 loopback WebSocket
    → 校验 ExtensionManifest
    → Dioxus UiWidgets 实时更新
```

## 环境准备

原生验证需要已安装 `rpi`、Rust/Cargo（含本机动态库编译工具链）和 Node.js。

```powershell
rpi --version
```

若 rpi 不在 PATH，设置 `RPI_WORK_SMOKE_BIN` 为明确的可执行文件路径。第一次构建可能需要从 crates.io 下载已锁定依赖。

## 1. 一条命令验证原生安装与执行

在仓库根目录：

```powershell
node tools/dev/extension-demo.mjs --verify
```

这会自动安装、加载、执行两轮、核对 DLL 内部计数、关闭宿主、卸载，再启动新宿主确认扩展消失。成功输出 `PASS`，证据写到 `artifacts/extension-demo-validation.json`。

**安装的是项目包，不是全局扩展。** 每次使用独立的 `target/extension-demo-*/project/.rpi` 和 `target/extension-demo-*/agent`；不会写入用户的全局扩展目录、会话或认证配置。

## 2. 客户端验证

用 [原生 Demo](../../examples/extension-demo/README.md) 中的 runner 检查计数工具及结算事件。`work-component-api` 和 GPUI 测试覆盖当前组件面板能力。Dioxus 的 Dll 与浏览器联动步骤见 [历史 Demo 指南](https://github.com/pi-rust/rpi-work/blob/2246984681e9185f04d7ac342f195f4b878b78c2/docs/guides/extension-demo.md)。

## 安全与协议边界

- Demo 工具只修改宿主进程内计数，不读写业务文件、不访问网络、不启动子进程；原生 DLL 本身仍以当前用户权限运行，不是 OS 沙箱。
- `__rpi` 宿主上下文允许存在，模型参数不使用 `deny_unknown_fields` 拒绝注入字段；`steps` 限定为 1–10 的整数。Demo fixture 固定请求 4 步。
- WebSocket 适配器只消费已知工具、当前调用 ID、固定 Demo 标记及有界数值；UI 数据由适配器构造，不接受任意插件 HTML/JS/CSS 或 action。
- 开发接口只绑定 loopback，使用每次生成的随机 token，并拒绝非 loopback 浏览器 Origin。token 不是节点登录或产品授权机制，不应分享、持久化或用于生产部署。
- UI 页面只位于测试 harness。正式应用没有增加 Demo 端点、隐式连接或真实插件管理 capability。
- 模型 fixture 只运行在 loopback；源码构建可能使用 Cargo 网络，`--offline` 是 rpi 启动网络检查开关，不能理解为整个操作系统断网。

新增扩展与真实宿主验收须遵循 [开发规范](development-standards.md)，整体分层见 [扩展架构](../architecture/extensions.md)。
