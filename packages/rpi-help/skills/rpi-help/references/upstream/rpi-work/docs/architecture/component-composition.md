# 节点、组件与界面组合的物理边界

Work 管理节点和宿主；HTTP 扩展只把 rpi 能力服务化。三层不互相冒充：

| 层 | 位置 | 职责 | 不承担 |
| --- | --- | --- | --- |
| rpi 能力 | rpi / rpi-package 的 rpi、extcore | Agent 执行、原生会话/资源能力、控制操作 | Work 的多项目 owner、Work HTTP/WebSocket 协议 |
| HTTP 适配 | rpi-package 的 `rpi-http` / `rpi-http-extension` | 把 rpi 能力暴露为认证 HTTP | Work 组件目录、Work 专用面板、Work 远程 UI 协议 |
| Work 节点与界面 | 本仓库 `work-node-runtime`、`work-node-service`、`work-node-host` 与客户端 | 唯一 `LocalWorkspace` owner、节点 HTTP 入口、组件包与专用面板 | rpi 能力实现、rpi-http 的实现细节 |

`rpi-http-extension` 是 rpi 侧插件 ABI 入口，不是 Work 的“节点宿主运行时”。
Work 不下载、不安装、不选择、不监督启动这个 DLL 来充当自己的宿主，也不在
桌面归档中打包它。Work 宿主使用本进程已有的 `LocalWorkspace` 同一 owner，
HTTP 入口（`work-node-service`）只接在这个 owner 上。

Work 的多项目 owner 不是 `rpi-http` 的实现；不要把它描述成新 HTTP 插件，
也不要声称 rpi 的新 HTTP 插件已经支持 Work 现有的远程工作空间协议。两个仓库
的协议各自演进，需要互操作时必须先核实并显式声明，不能用“都是 HTTP”推断。

```mermaid
flowchart LR
  Work[Work UI 通用组合] --> Client[WorkspaceClient]
  Client --> Owner[work-node-runtime LocalWorkspace]
  HTTP[work-node-service HTTP/WebSocket] --> Owner
  Panel[Work 组件包专用面板] --> Client
  Rpi[rpi 能力] --> RpiHttp[rpi-http 适配]
  RpiHttp --> RpiClients[rpi-http 自己的客户端]
```

## Work 内的组件源码

专用 HTTP 设置面板和通用组件桥现在都是 Work 仓库的普通 crate，不再来自
`vendor/` 快照：

| crate | 职责 |
| --- | --- |
| `crates/components/work-component-api` | 组件包 Bundle/清单/面板/能力契约、校验与隔离 MessageChannel 桥 |
| `crates/components/work-http-component` | 远程访问专用面板（共享开关、监听 IP/端口、分享地址、新节点密码）与动作映射 |

内置组件的面板文档和动作映射在组件 crate 中。GPUI 的「设置 → 工作协同」
通过宿主接口提供共享、连接与扫码授权。节点组件目录、安装和能力调用由
`work-node-service` 提供；当前 GPUI 和 Flutter 界面没有通用组件包安装页。

## 组件包协议

内置包和下载安装包使用同一 Bundle、目录、面板和能力调用协议：

- 目录：`GET /api/v1/components` 返回当前节点组件；
- 安装：`POST /api/v1/components` 校验包与显式能力授权；
- 面板：`GET /api/v1/components/{id}/panels/{panel}` 返回文档，不执行代码；
- 调用：`POST /api/v1/components/{id}/call` 只调用已声明、已授权的宿主能力；
- 卸载：`DELETE /api/v1/components/{id}` 移除用户安装包。

这些接口沿用现有认证、Host/Origin、共享撤权和执行 admission。HTTP 请求不能
通过参数伪装成本机调用；本机限定的能力（例如修改共享策略）在远程侧不因
“装了 UI 包”而变成可用。面板获取返回 JSON 文档，实际执行只发生在客户端
隔离 frame 内。摘要证明内容一致性，不证明发布者身份。

旧 Web 客户端曾提供目录、面板与组件包安装界面。现行节点协议的安装接口处理
界面包与能力授权；原生执行环境由节点宿主管理。

隔离 frame、主题令牌和 MessageChannel 动作桥不授予父页面 DOM 或凭据访问。
组件不能把本机限定的能力改成远程可用。设备页保留连接和二维码授权等通用能力。

桌面 TAR 插件也使用 Component Bundle 的面板身份、文档和摘要校验。安装器核对每个 `inspector.tabs` 面板与同一插件的贡献并绑定归档授权。GPUI 为只读面板提供原生排版。交互面板在 macOS 通过独立 WebView 内的隔离 iframe 按需挂载，动作经专用端口进入桌面。桌面执行草稿动作，节点能力经当前绑定的 `WorkspaceClient` 转发给已安装且获准的节点组件。[桌面插件规范](../guides/work-plugin-spec.md#交互式面板)

从 DeepSeek Harness 复用的设计思路是由宿主声明挂载位置，插件注册贡献，贡献的运行实例随挂载位置和作用域销毁。桌面的挂载位置仍使用现有 v2 `ui` 贡献，能力审批使用 TAR 摘要。[DeepSeek Harness 槽位声明和生命周期](https://github.com/deepseek-ai/deepseek-harness/blob/841f76d3c51966375ebed9b25512ebce4ac02079/docs/subsystems/slots.zh.md#声明与生命周期)

## 远程访问专用面板

Work 的 `work-http-component` 提供共享开关、监听 IP/端口、分享地址和新节点
密码。配置由节点保存，密码只保存与现有认证一致的摘要，不进入状态响应。保存
不替换监听器、不停止任务，并明确提示下次启动生效；显式启动参数优先，其次保存
的配置，再使用环境默认值。监听配置损坏或端口冲突时，公开 HTTP 失败，本机
入口仍可修复配置。0 端口使用实际分配端口生成地址和 Host allowlist。

Work 本机入口直接访问 `LocalWorkspace`；公开 HTTP 适配同一 owner，并执行网络认证。关闭共享
撤销公开会话和连接，不停止 owner、任务或本机访问。

## 验证

运行结构检查和节点的组件集成测试：

```powershell
node tools/review/check-structure.cjs
cargo test --locked -p work-node-service --test components
```

组件与 HTTP 的 Rust 集成测试以 `work-node-service/tests` 为准；本页不再要求构建或加载
`rpi_http_extension` 作为 Work 宿主。原生能力是否可用由 rpi/rpi-http 自己的
验收决定，不能用 Work 的组件页或归档证明。

## 分发状态

桌面归档由 GPUI 发布流程生成，签名更新入口为 `gpui-update.json` 和对应签名。
rpi HTTP 扩展独立发布并验收 ABI 和平台支持。当前平台产物见
[构建与平台产物](../guides/ci-builds.md)。

本文说明源码边界，不维护某次交付的发布状态；迁移经过见
[历史记录](../archive/node-extension-migration.md)。
