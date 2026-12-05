# 桌面插件平台验收

本次验收使用未插桩的 WorkrPi Linux X11 应用、隔离桌面配置和测试节点。用量节点通过回环测试供应商完成两条原生会话，分别保存在两个项目中。每条会话的保存记录包含 61 个输入 token、9 个输出 token、0 个缓存读取和写入 token，以及 `0.000149` 的费用。第二个节点没有用量记录。

| 验收项 | 结果与证据 |
| --- | --- |
| 安装、授权和首页入口 | 通过插件设置导入 TAR 并授权。从无项目首页侧栏打开仪表盘，随后添加项目并打开会话。[安装包](../../../examples/work-plugin-token-usage/token-usage-1.0.1.tar) · [无项目首页](token-usage-no-project.png) |
| 归档导出和再导入 | 成品桌面导出的 TAR 与原始安装包逐字节一致，再导入时显示授权预览。安装系统中文字体并重启后，资源目录和插件页的汉字正常显示。[中文插件页](plugin-import-export-zh.png) |
| 跨会话用量和主题 | 同一次查询返回两个项目的原生会话记录，表格显示记录中的模型、用量及费用。[浅色](token-usage-light.png) · [深色](token-usage-dark.png) |
| 日期和节点 | 排除当天后两条记录均消失。切换到另一个项目的会话时，日期和查询结果保留。切换到第二个已认证节点得到空结果。[跨项目日期筛选](token-usage-date-filter.png) · [第二节点](token-usage-other-node.png) |
| 挂载点、菜单和输入区 | 验证 Rust 代码块包裹、按配置替换、同一组件在消息和面板内复用、从非当前会话的行菜单打开评审、标题栏 View、面板 Pin，以及通过插件控件写入可编辑草稿。[包裹和 Pin](review-pinned-wrap.png) · [行菜单动作](review-row-action.png) · [输入区草稿](review-composer-control.png) |
| 实时投影和可选绑定 | Linux 原生宿主验证了会话、工作区、聊天、草稿和主题投影。取消订阅后停止更新，撤销授权后恢复声明式文本。无项目时打开可选会话页签，首次选择会话保留同一个 WebKit 子窗口，切到第二个会话时创建新实例。[首次绑定](optional-session-first-binding.png) |
| 配置和开发重载 | 从启用引导打开插件设置，并关闭引导。更换开发 TAR 后更新可见贡献，删除 TAR 后卸载，恢复 TAR 后重新激活。[启用引导](review-onboarding.png) |

## 平台和回归

- Linux X11 完整构建、原生 WebKitGTK 回归及上述成品桌面操作通过。面板与工作台之间转移焦点保留面板。直接聚焦外部窗口会销毁当前面板。无法建立原生宿主时显示声明式文本。
- macOS 完整构建通过。独立 WKWebView 回归验证了隔离、主题、宿主事件、调用往返、销毁和握手超时。当前执行进程缺少 macOS 图形输入权限，成品交互验收在 Linux 完成。
- Windows x64 和 ARM64 均在真实 WebView2 Runtime 上通过三项原生回归及桌面全目标 Clippy。Win32 窗口加载正式面板，验证沙箱隔离源、主题更新、宿主事件、请求往返、释放和握手超时。仪表盘回归导入实际 TAR，验证归档摘要和两个用量权限、撤销后拒绝调用，以及文本回退声明的留存。[x64 日志](https://github.com/pi-rust/rpi-work/actions/runs/47335590650/job/145050003147) · [ARM64 日志](https://github.com/pi-rust/rpi-work/actions/runs/47335590650/job/145050003673)
- Windows x64 成品使用隔离配置，以正式 CLI 安装同一 TAR，从无项目首页打开仪表盘。本机节点成功返回空用量结果。在资源目录撤销面板授权并重新打开页签后，桌面显示声明式文本，查询控件消失。Windows ARM64 的运行覆盖范围为上述原生回归。[成品运行](https://github.com/pi-rust/rpi-work/actions/runs/47337345050/job/145056001475) · [交互仪表盘](windows-token-usage.png) · [撤销文本回退](windows-token-usage-revoked.png) · [完整截图](https://github.com/pi-rust/rpi-work/actions/runs/47337345050/artifacts/15842440656)
- 用量 HTTP 回归验证鉴权和时间范围。使用已安装的原生会话读取器运行的回归验证保存记录与分叉去重。插件契约和注册测试覆盖优先级、生命周期及开发归档删除。

[插件作者规范与原生桥回归命令](../../guides/work-plugin-spec.md) · [Token 用量示例](../../../examples/work-plugin-token-usage/README.md)
