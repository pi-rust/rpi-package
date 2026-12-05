# RpiWork 移动端

Flutter 客户端面向 Android 和 iOS。手机可以通过最近连接、局域网发现、共享密码和一次性二维码打开 RPI Work 节点。项目、会话和任务继续由该节点管理。

## 连接和会话

1. 在目标电脑打开 WorkrPi，进入「设置 → 工作协同」，开启「允许 WorkrPi 连接」，再依次选择「扫码授权」和「签发授权」。二维码中的节点地址须能从手机访问。
2. 在手机打开相机，或从系统相册选取二维码。核对界面显示的节点地址，再点「授权连接」。
3. 按项目筛选会话或搜索标题，也可以新建项目和会话。会话菜单提供重命名、置顶、归档和恢复。
4. 会话支持查看历史、发送消息与剪贴板附件、接收流式 Markdown 回复以及查看工具结果。停止和回答节点交互请求取决于当前会话发布的能力。

点输入栏的回形针打开「附件」面板，在这里查看或移除草稿附件。点「选择文件」打开系统文件选择器。长按输入框选择「粘贴」也可添加剪贴板中的图片或文件。粘贴纯文本会在输入框中插入文字。附件加入当前会话草稿，可逐个移除，随消息一起发送。支持 PNG/JPEG（最多 4 张，单张 1 MiB、合计 2 MiB，宽高不超过 2000 像素）和 UTF-8 文本文件（消息和文本附件合计 32 KiB）。图片发送需要会话支持有序内容块。

历史消息和实时消息沿用 GPUI 的附件显示规则。文本附件和项目文件引用保留在消息正文中，用户发送的图片显示为 `[图片附件]`，Markdown 图片显示「图片（未加载）：」和替代文字。点击回复中的 HTTP(S) 链接可在系统浏览器打开。

启动后直接进入工作区，并读取上次使用的节点上已缓存的项目和会话。欢迎页集中显示快捷提示和输入卡片，手机端从左上角打开侧栏查看项目和最近会话，宽屏端可同时查看。尝试输入或发送时，客户端会在需要时引导连接节点。App 在后台自动查找局域网内开启发现功能的节点。选择附近节点后，用该电脑签发的二维码授权。最近连接保存在手机上，节点授权由系统安全存储保存。离线时可以从最近连接打开已缓存的会话列表和消息。节点恢复后，客户端会重新同步。离线点击发送会提示连接节点，草稿保留在当前会话，恢复后需要手动发送。会话离开前台时暂停订阅，恢复时重新读取快照并追赶事件。

扫码连接使用桌面节点的 App TLS 入口，默认端口为 `13033`。App 在发送票据前核对二维码中的节点证书指纹。提示词、历史、项目文件、图片、音频和实时事件均经同一套 TLS 信任策略传输。请使用新版桌面重新签发扫码授权。也可用用户名 `work` 和共享密码登录具有系统信任证书的 HTTPS 节点。移动端覆盖项目与对话主流程。支持在线更新的 Android ARM64 安装可在「应用更新」中检查、下载并安装正式发布包。移动端使用独立应用标识 `com.pirust.rpiwork.mobile`，可与旧 Android 客户端并存。

## 本地构建

使用 Flutter 3.50.1 和 Dart 3.14。Android 构建使用 JDK 21、Android SDK 36 和 NDK 28.2.13676358。iOS 需安装完整 Xcode 和 iOS SDK，真机运行需要在 Xcode 配置签名。

```sh
cd apps/work-mobile
flutter pub get
flutter analyze
flutter test
flutter run -d DEVICE_ID
```

Android 调试 APK 可用 `flutter build apk --debug` 构建。用于分发的 Android 和 iOS 构建需要单独配置发布签名。

## 真实节点协议验证

从仓库根目录编译独立 fixture，再运行移动端测试。测试在临时目录启动 Rust 节点和协议 Agent，验证二维码授权、项目和会话读取、发送提示、实时回复、结算和断线后的事件补发。

```sh
cargo build --locked -p work-node-service --example desktop_fixture -p work-client --bin rpc-fixture
export WORK_MOBILE_NODE_FIXTURE="$PWD/target/debug/examples/desktop_fixture"
export WORK_MOBILE_RPC_FIXTURE="$PWD/target/debug/rpc-fixture"
cd apps/work-mobile
flutter test
```
