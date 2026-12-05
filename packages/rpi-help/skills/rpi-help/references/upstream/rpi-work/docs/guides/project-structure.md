# 项目结构与依赖边界

```text
apps/
  work-mobile/           Flutter Android/iOS 客户端
  work-desktop/          GPUI 原生桌面应用（独立 workspace，有单独的构建和发布流程）
  work-cli/              节点诊断 CLI
crates/
  foundation/
    work-node-api/       节点 DTO、NodeApi、会话/原生资源/realtime 契约
    work-plugin-api/     Work 插件 TAR、清单和贡献项校验
    work-core/           重导出 API、事件规范化与运行投影、惰性扩展设计
  node/
    work-node-runtime/   实际 workspace owner、RPC/ACP、资源及源码服务
  transport/
    work-http-runtime/   认证、Host/Origin、共享与一次性授权
    work-node-service/   同 owner 的 HTTP/WebSocket、测试和静态 Web 托管
  client/
    work-client/         本机/远程 adapter、连接恢复、消息投影
    work-viewmodel/      渲染器无关的展示逻辑（转写、工具摘要、主题、分页）
  host/
    work-node-host/      实际 owner 启动、数据锁、组件绑定与退出
    work-host/           应用宿主门面与本机 client 包装
  components/
    work-component-api/  UI Bundle、能力注册/授权、隔离动作桥
    work-http-component/ 专用远程访问面板
  update/
    work-update/         签名更新与安装适配
assets/vendor/           原型与历史 Web 客户端使用的二维码、Mermaid 库及许可证
design/prototype/        冻结的 HTML 原型和原型资源
design/reui-codex/       React 工作台的迁移记录
examples/work-plugin/    可打包导入的 Work 插件示例
tests/
  e2e/                   正式应用的集成回归
  design/                HTML 原型及设计对照测试
  fixtures/              隔离 HTTP/WebSocket 节点与源码审查基准
  support/               本仓库浏览器测试依赖解析
tools/
  dev/                   开发工具、资源打包与主题生成
  review/                截图、布局审查、对照图册
    archive/             历史的一次性诊断与协作工具
scripts/ci/              平台打包、签名和 Rust 检查
docs/                    guides、architecture、design、reviews、archive、images、release-notes
artifacts/               忽略的本次截图与报告
target/                  忽略的编译、下载、日志与临时验证数据
.rpi/                    忽略的本机 Agent 会话
```

`work-viewmodel` 存放不依赖任何窗口工具包的展示规则，`work-desktop` 负责桌面布局与平台适配；`work-node-api` 是共享契约实际位置；`work-core::api` 重导出契约并保留纯客户端投影。`work-node-runtime` 持有权威 `LocalWorkspace`；`work-client` 本机 facade 包装同一个 owner，远端使用 HTTP/WebSocket。`work-node-service` 适配已有 owner，并在同一 crate 保留集成测试和 examples；生产服务依赖不引用 `work-client`。`work-node-host` 实现无 GUI 宿主生命周期，`work-host` 提供应用门面。当前工作区成员均为私有包。`work-component-api` 是通用组件包契约、校验、授权与隔离面板桥；`work-http-component` 是 Work 内部的远程访问专用面板。桌面不启动 standalone `rpi-http`，也不把 rpi HTTP 扩展当作自己的宿主运行时；HTTP 入口只接在同一 owner 上。完整依赖见[架构总览](../architecture/overview.md)，具体传输见 [架构与传输边界](../architecture/transport.md) 和[组件组合](../architecture/component-composition.md)，新增和修改代码须遵循 [开发规范](development-standards.md)。

设计原型独立保留，可复现历史视觉验证。正式客户端的构建入口分别见 [GPUI 桌面端](../../apps/work-desktop/README.md)和 [Flutter 移动端](../../apps/work-mobile/README.md)。

## 常用命令

在仓库根目录运行：

```bash
task desktop
cargo test --workspace --locked
cargo clippy --workspace --all-targets --locked -- -D warnings
node tools/review/check-structure.cjs
node tools/review/check-node-boundaries.cjs
```

HTML 设计原型可以用 `node tools/review/ui-review-server.mjs` 预览。浏览器验证依赖通过 `npm ci --prefix tools` 安装。

历史流程见[归档索引](../archive/README.md)。截图、报告和本机配置的放置规则见[测试产物规则](testing-artifacts.md)。
