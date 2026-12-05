# 应用更新

[最新正式版](https://github.com/pi-rust/rpi-work/releases/latest)同时提供 GPUI 桌面包和 Flutter Android APK。桌面和 Android 使用各自的更新入口。

## GPUI 桌面端

桌面客户端从配置的更新源读取 `gpui-update.json` 和 `gpui-update.json.sig`，用内置公钥验证 Ed25519 签名，再按系统和架构下载更新包并校验 SHA-256。原地更新沿用当前安装的应用包或可执行文件名称。手动安装时下载 `WorkrPi.zip`，解压后打开对应系统和架构目录中的应用。

## Flutter Android

从配对页或「工作台设置 → 应用更新」检查最新版本。客户端验证 APK 的 SHA-256、包名、版本和签名，最后由 Android 系统确认安装。正式 APK 使用仓库固定的签名证书；安装过临时签名版的设备需要先卸载临时版。

## 更新源配置

在桌面「设置 → 关于 → 应用更新 → 代理设置和 CDN 加速」中填写更新网络地址。代理支持 HTTP、HTTPS、SOCKS5 和 SOCKS5H，例如 `http://127.0.0.1:7890`。CDN 填提供 `latest.json` 的 HTTPS 发布目录，例如 `https://cdn.example.com/rpi-work/releases`。两个字段可以单独使用，也可以同时填写，让 CDN 请求经过代理。保存后，下次检查或下载更新即使用新设置。清空并保存可恢复该字段的默认设置。

默认更新源为 GitHub。部署者也可在桌面启动环境中设置以下值，或将它们作为同名构建变量传给 Cargo 或 Flutter。GitHub Actions 也读取同名仓库变量。桌面优先使用界面保存的 CDN，其次为启动环境和构建时配置。

```env
RPI_WORK_UPDATE_METADATA_URL=https://assets.bigfisharc.cn/rpi-work/releases/latest.json
RPI_WORK_UPDATE_RELEASES_URL=https://assets.bigfisharc.cn/rpi-work/releases
```

`latest.json` 采用 GitHub Release JSON 结构。下载根地址下按 `download/v<版本>/<文件>` 提供签名清单、桌面包和 APK。桌面的 App 下载二维码使用部署者配置的下载根地址下的 `latest/download/rpi-work-android-arm64.apk`，也可通过 `RPI_WORK_APP_DOWNLOAD_URL` 单独指定。 [CDN 发布流程](ci-builds.md#rustfs-cdn-镜像)

发布、签名和 CI 步骤见[构建与发布指南](ci-builds.md)。[旧版 Dioxus 更新记录](https://github.com/pi-rust/rpi-work/tree/8c57933a73c5313ddca618ff1a93eec6fc34d695/docs/guides/automatic-updates.md)保留旧安装包的行为与迁移背景。
