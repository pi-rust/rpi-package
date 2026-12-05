# GitHub Actions 构建与发布

**GPUI desktop and Rust checks** 在推送到 `main` 或 `master`、推送 `v*` 标签、提交 PR 或手动运行时触发。每个桌面 runner 使用 `apps/work-desktop/Cargo.lock` 构建当前提交，先执行格式检查、单测和严格 Clippy，再编译并打包 GPUI release。共享 Rust 检查在 Linux 上并行运行。 [工作流配置](../../.github/workflows/build.yml)

| 平台 | Rust target | Runner | 制品 |
| --- | --- | --- | --- |
| macOS Apple Silicon | `aarch64-apple-darwin` | `macos-15` | `WorkrPi-macos-arm64` |
| macOS Intel | `x86_64-apple-darwin` | `macos-15-intel` | `WorkrPi-macos-x64` |
| Linux x64 | `x86_64-unknown-linux-gnu` | `ubuntu-24.04` | `WorkrPi-linux-x64` |
| Linux ARM64 | `aarch64-unknown-linux-gnu` | `ubuntu-24.04-arm` | `WorkrPi-linux-arm64` |
| Windows x64 | `x86_64-pc-windows-msvc` | `windows-2022` | `WorkrPi-windows-x64` |
| Windows ARM64 | `aarch64-pc-windows-msvc` | `windows-11-arm` | `WorkrPi-windows-arm64` |

GitHub Release 的桌面下载文件名为 `WorkrPi.zip`。解压后选择对应系统和架构的目录。macOS 打开 `WorkrPi.app`，Windows 运行 `WorkrPi.exe`，Linux 运行 `WorkrPi`。应用自动更新使用原有的 `rpi-work-*` 更新包和签名清单。CLI 压缩包沿用 `rpi-work-cli-*`，解压后运行 `rpi-work`。

只需要单个平台时，可从运行页面的 **Artifacts** 下载对应制品。其中桌面包的文件名为 `WorkrPi.zip`（macOS、Windows）或 `WorkrPi.tar.gz`（Linux）。制品保留 14 天，附带 SHA-256 校验文件。打包步骤解包核对可执行文件架构、应用名称和图标。 [GitHub Actions](https://github.com/pi-rust/rpi-work/actions/workflows/build.yml) · [本机编译说明](../../apps/work-desktop/README.md#构建与平台)

## Flutter Android APK

`Flutter Android / arm64` 使用 Flutter 3.50.1、JDK 21、Android SDK 36 和 NDK 28.2.13676358 构建 ARM64 APK。分支、PR 和手动运行可从 **Artifacts → rpi-work-android-arm64** 下载临时签名的 `rpi-work-android-arm64-dev.apk`。版本标签使用仓库现有的 `ANDROID_KEYSTORE_BASE64` 和 `ANDROID_KEYSTORE_PASSWORD` 签名，并校验签名、应用 ID 和 ABI。安装过临时签名版的设备需要先卸载临时版，才能安装固定签名的正式 APK。

Android 客户端可在配对页右上角或「工作台设置 → 应用更新」手动检查。开启「自动更新」后，应用在启动和前台使用期间检查并下载新版。默认读取此仓库的最新正式 Release，也可在构建时选择 CDN。更新要求同时发布 `rpi-work-android-arm64.apk` 和对应的 `.sha256`。客户端会校验 SHA-256、包名、版本和签名，最终由用户在 Android 系统安装界面确认。

## 发布桌面版和 Android APK

**Daily release** 每天北京时间 09:17 检查 `main`。如果当天还没有正式发布，且 `main` 相比最新正式版本有文件变化，工作流会更新版本与发布说明，推送版本提交和标签，再启动下方的完整发布验证。版本号按补丁版本递增。构建失败时，下次定时检查会重试待发布标签。如果 `main` 已有新改动，就递增版本并构建新的提交。手动运行 **Daily release** 可以预览。如需立即重试当前待发布标签，可在 **GPUI desktop and Rust checks** 中选择该标签。 [每日发布工作流](../../.github/workflows/daily-release.yml)

也可以手动准备新版本。

1. 更新 `apps/work-desktop/Cargo.toml`、同目录的 `Cargo.lock` 和发布说明。 [发布说明](../../apps/work-desktop/RELEASE.md)
2. 在提交上创建并推送匹配的 `v<版本>` 标签。Android 构建从标签读取版本名，并按 `major × 1000000 + minor × 10000 + patch × 100 + 1` 生成递增的基础版本号，其中次版本和修订版本各支持两位数字。Flutter 为 ARM64 APK 追加固定的 `2000` 偏移。
3. 六个桌面平台、Flutter Android 和共享 Rust 检查通过后，发布任务复验 SHA-256，再将 `WorkrPi.zip`、自动更新附件、CLI 压缩包、`rpi-work-android-arm64.apk` 和校验文件上传到草稿 Release。附件核对通过后公开发布。APK 可在 Release 的 **Assets** 下直接下载。 [GitHub Releases](https://github.com/pi-rust/rpi-work/releases/latest)

## RustFS CDN 镜像

GitHub Release 公开后，**Publish and verify the CDN mirror** 读取正式版本附件，按发布摘要校验，再上传到 RustFS。版本对象保存在 `rpi-work/releases/download/v<版本>/`。已存在且摘要一致的文件可复用，内容不同会报错。每个文件都会经公网 CDN 下载回验 SHA-256。当前 GitHub 最新版通过回验后，任务更新 `rpi-work/releases/latest/download/` 下的 APK 下载入口，最后更新 `rpi-work/releases/latest.json`。

Actions 使用与 `pi-rust` 相同的 Secrets 名称 `RPI_RUSTFS_ENDPOINT`、`RPI_RUSTFS_BUCKET`、`RPI_RUSTFS_ACCESS_KEY` 和 `RPI_RUSTFS_SECRET_KEY`。自动发布在这四项全部缺省时跳过镜像，手动补发要求四项齐全。`RPI_CDN_BASE_URL` 可设为 Secret 或仓库变量，默认 `https://assets.bigfisharc.cn`。镜像报错会显示在独立作业中。可重跑失败作业，也可从 `main` 手动运行 **GPUI desktop and Rust checks**，填写 `cdn_release_tag` 补发已发布的版本。

在 Actions 仓库变量中配置以下两个值，即可把后续桌面包和 Android APK 的默认更新源设为 CDN。可先用 `cdn_release_tag` 补发当前版本，再切换构建的默认源。桌面也支持在运行时覆盖这两个值。 [客户端更新源配置](automatic-updates.md#更新源配置)

```env
RPI_WORK_UPDATE_METADATA_URL=https://assets.bigfisharc.cn/rpi-work/releases/latest.json
RPI_WORK_UPDATE_RELEASES_URL=https://assets.bigfisharc.cn/rpi-work/releases
```

[查看旧版 Dioxus 的历史构建流程](https://github.com/pi-rust/rpi-work/tree/8c57933a73c5313ddca618ff1a93eec6fc34d695/docs/guides/ci-builds.md)。
