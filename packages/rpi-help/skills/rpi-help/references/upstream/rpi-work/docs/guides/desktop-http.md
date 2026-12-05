# 桌面节点的 HTTP 入口与共享

GPUI 桌面的本机调用与 HTTP/WebSocket 入口使用同一工作区。手机或其他桌面客户端访问这个节点时，读取同一份项目和会话数据。使用 `task node` 启动的独立上游节点拥有自己的工作区。

## 独立访问入口

| 入口 | 默认端口 | 使用方式 |
| --- | --- | --- |
| 远程协作 | `13031` | 桌面「设置 → 工作协同」控制远程协作；独立 CLI 可以连接此入口 |
| Web | `13032` | 在「设置 → 工作协同 → Web 访问」独立开启。内置桌面服务即可提供入口，需要 Web 资源或已配置的同源代理 |
| 授权 HTTPS | `13033` | 开启远程协作后，通过「扫码授权」为桌面或手机签发一次性票据 |

首次没有共享偏好时，远程协作和 Web 访问均默认关闭。对应偏好保存在数据目录中的 `sharing.json` 和 `web-sharing.json`。关掉一个入口只影响该入口的授权和连接，本机任务可以继续。绑定失败会在桌面协同状态中显示；无头节点如何报告启动结果，见 [无头节点指南](headless-node.md)。

`task`、`task dev`、`task dev:desktop` 和 `task desktop` 都启动 GPUI 窗口。配置 Web 资源或代理时需单独准备 Web 入口。启动前请避免对同一数据目录同时运行一个桌面 owner 和另一个无头 owner。

## 配置

| 环境变量 | 用途 |
| --- | --- |
| `RPI_WORK_HTTP_BIND`、`RPI_WORK_HTTP_PORT` | 远程协作监听地址和端口，初始默认 `0.0.0.0:13031`；可通过协同配置调整 |
| `RPI_WORK_HTTP_PASSWORD` | 节点登录密码；未设置时兼容 `RPI_HTTP_PASSWORD`，无头启动需要非空显式值 |
| `RPI_WORK_HTTP_PUBLIC_URL`、`RPI_WORK_HTTP_ALLOWED_HOSTS` | 远程协作的公开 origin 与额外允许的 Host authority |
| `RPI_WORK_WEB_LISTEN_PORT`、`RPI_WORK_WEB_PUBLIC_URL` | Web 监听端口及公开 origin |
| `RPI_WORK_HTTP_ASSETS` | 节点同源提供的已有 Web 资源目录 |
| `RPI_WORK_HTTP_WEB_PORT` | 声明已配置的同源 Web 代理端口 |
| `RPI_WORK_APP_TLS_PORT`、`RPI_WORK_APP_TLS_PUBLIC_URL` | App TLS 监听端口及手机可达的 HTTPS origin |
| `RPI_WORK_PROJECTS_ROOT` | 节点项目浏览及默认创建目录的绝对路径 |

直接运行二进制时通过进程环境提供变量。`task` 还会从本地 `.env.local` 载入环境。已保存的协同配置可覆盖环境提供的远程协作监听默认值。公开地址应与实际访问方式一致；Host、Origin 和密码检查继续有效。

### 登录和授权

Web 在自己的访问入口登录，可在「Web 设置」中设置浏览器登录用的共享密码，重启 WorkrPi 后生效。桌面和移动端可通过授权 HTTPS 入口连接，连接设备需要能访问二维码中的地址和端口。[一次性扫码授权](node-connection.md#一次性扫码授权)

### 验证

使用 [Rust 工作区测试](../../tests/README.md) 中 `work-node-service` 的共享 owner、二维码和实时协议用例。历史桌面 Web 代理和后台托盘说明见 [旧客户端 HTTP 托管指南](https://github.com/pi-rust/rpi-work/blob/2246984681e9185f04d7ac342f195f4b878b78c2/docs/guides/desktop-http.md)。
