# rpi-web

[English](README.md)

在浏览器中使用原生 `rpi` Agent。工作区提供项目和会话管理、流式对话、工具提问、Markdown、文件预览和 Git 差异。项目文件及模型凭据由运行服务的机器提供。

## 安装和启动

配置原生 `rpi` 的模型和凭据，在目标项目目录执行以下命令。启动后打开终端显示的 URL，默认监听 `127.0.0.1:3030`。

```bash
rpi install rpi-web --github pi-rust/rpi-extension
rpi --webserver=init
rpi --webserver
```

`=init` 创建 `.rpi/web.json`，保留同名已有文件。可用 `rpi --webserver=/path/to/web.json` 显式加载配置。`--web` 是兼容别名。`--port` 和 `--bind` 可以临时覆盖监听设置。独立程序也支持相同的项目配置和内置前端。

```bash
rpi-web --project /path/to/project --rpi-bin /path/to/rpi --port 3031
rpi-web --config /path/to/web.json
```

默认按内置值、全局配置、项目 `.rpi/web.json`、命令行选项的顺序覆盖。全局配置通常在 `~/.rpi/agent/web.json`，也受 `RPI_CODING_AGENT_DIR` 影响。配置里的相对路径以配置文件所在目录为基准，因此项目配置中可用 `"project": ".."`。额外项目可加入 `projects`，也可用 `projectsRoot` 指定浏览器创建项目的管理目录。使用 Git 功能时让服务进程能在 `PATH` 中找到 Git。

## 对话、运行明细和文件

- 从项目列表新建会话。用 Ctrl / Cmd + K 搜索会话，用 Ctrl / Cmd + F 搜索当前对话。左侧提问时间线可查看已加载消息，兼容宿主还支持分页查看历史。使用 **回到最新消息** 返回实时对话。
- 在 **设置 → 底部指标显示** 中切换缓存命中、上下文和会话工作时长。**明细** 入口始终可用，可查看用量、模型设置、执行轨迹和折叠的诊断信息。助手消息结束时会刷新原生上下文估算。宿主缺少估算时，Web 可根据最近助手消息的用量和已知模型窗口显示上下文。
- 在工具栏打开 **切换项目文件面板**，可查看文件源码和 Git 差异。打开 `.md`、`.markdown` 或 `.mdx` 文件后点击 **预览排版**，可查看与消息文件链接相同的只读 Markdown 预览。用 **查看源码** 切换到带行号的文本。预览中的相对链接和图片以该文件所在目录及检出目录为基准。
- 消息中的项目文件链接也可打开只读预览，支持源代码、Markdown、常见栅格图片、HTML、PDF 和 `.xlsx`。部分 Office 文件可下载后用桌面程序打开。服务端检查项目范围、敏感路径和文件大小。截图等栅格图片上限为 20 MiB，文档和下载上限为 40 MiB。
- 支持能力的宿主可用 `/compact` 压缩上下文。中断后可通过 **继续** 或 `/continue` 提交恢复操作，具体行为取决于原生宿主的能力和会话状态。

## 服务访问和数据

- 远程访问时配置监听 IP、`RPI_WEB_ALLOWED_HOSTS` 和 `RPI_WEB_PASSWORD`。对外使用 HTTPS，反向代理保留 Host，传递 HTTPS 协议并关闭 SSE 响应缓冲。访问口令是服务级的，登录用户共用该服务的项目和会话。
- 原生宿主保存会话记录。注册表默认为 `~/.rpi-web/sessions.json`，保存标题等组织信息。可用 `sessionDir` 和 `registry` 指定存储位置。每个注册表只运行一个写入方。需要自动释放空闲会话的原生进程时，配置 `sessionTimeoutSeconds`。
- 普通会话各自使用一个原生 RPC 子进程。macOS 可选择 `hostArea` 接入共享区域。Unix 可用 `localHostSocket` 接入同用户运行的本地 Host。两种接入设置互斥。

## 参考

- [配置发现和优先级](README.md#recommended-save-startup-settings-in-rpi)、[启动选项](README.md#startup-options)及[远程访问](README.md#lan-and-server-access)
- [文件预览与链接](README.md#message-links-and-branding)、[快捷键](README.md#commands-and-keyboard-shortcuts)及[持久化](README.md#persistence-and-upgrades)
- [开发与 API](README.md#development-and-api-reference)、[Android 客户端](android/README.md)及 [HTTP 适配器](../rpi-httpcore/README.zh-CN.md)
