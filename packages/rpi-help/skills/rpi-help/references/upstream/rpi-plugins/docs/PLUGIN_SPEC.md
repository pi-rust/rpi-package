# WorkrPi 插件仓库与打包规范

一个插件对应一份未压缩的 POSIX ustar TAR。归档根目录必须有 UTF-8 的 `plugin.json`。同一归档可包含桌面贡献、原生 Package、独立 Skills、预构建 rpi 扩展，也可引用已经安装的全局资源。

## 源码布局

```text
Cargo.toml                         # workspace 和共享依赖
Cargo.lock                         # CI 使用 --locked
crates/
  review-core/                     # 与宿主无关的 Rust 逻辑
  review-extension/                # 依赖逻辑 crate 的 rpi cdylib
plugins/
  review-workbench/
    plugin.json                    # 插件清单与截图采集配方
    screenshots/                  # 3–10 张发布用 PNG
    resources/
      review-kit/prompts/system.md # 原生 Package 示例
      review-checklist/SKILL.md    # 独立 Skill 示例
scripts/pack.py                     # 按清单组装 TAR 和 SHA-256
```

新增插件时，在 `plugins/` 创建独立目录，提交清单、随包资源、截图配方和 PNG。需要原生代码时，在 `crates/` 添加 `cdylib` crate，通过锁定的 `rpi-plugin-sdk` 注册工具、命令或钩子。可复用逻辑可放入普通 library crate。界面和文本资源可独立发行，无需为它们创建 crate。多个插件可以复用 workspace crate，插件的 ID、版本和清单独立维护。

## 清单契约

| 字段 | 规则 |
| --- | --- |
| `schemaVersion` | 整数 `1` 或 `2`。v2 支持桌面挂载点和原生资源依赖。 |
| `id` | 稳定的插件 ID，例如 `review-workbench`。可使用单段或以点分隔的多段，总长最多 64 字节。每段以小写字母开头，可含小写字母、数字和连字符，段末为字母或数字。 |
| `version`、`name` | SemVer 发行版本和用于展示的非空单行名称。已发行的同 ID、同版本保持 TAR 字节一致。 |
| `engines.work` | 桌面版本范围，使用 Cargo SemVer 语法。范围应涵盖实际验证的 Work 版本。 |
| `resources` | 可选，最多 16 项。每项声明 `kind`、`name`、精确 SemVer `version` 和 `source`。同种资源名唯一。 |
| `contributions` | 可选，v1 最多 8 项，v2 最多 32 项。每项有插件内唯一的稳定 `id` 和明确的 `type`。 |
| `screenshotCapture` | 源码清单中的采集配方。稳定发行必填。打包器将其从 TAR 内的安装清单移除。 |
| `nameEn`、`descriptionZh`、`descriptionEn` | 官网用于上架的双语文案。`name` 是中文展示名。打包时移除这些文案字段和可选的 `description`。 |

清单至少声明一项资源、界面贡献或 v2 原生资源依赖。`resources` 支持以下来源。

| `kind` | `source` | 约定 |
| --- | --- | --- |
| `package` | `{"type":"bundled","path":"resources/…"}` | Package 内含原生 `prompts/`、`skills/` 或 `themes/` 内容。 |
| `skill` | `{"type":"bundled","path":"resources/…"}` | 根目录包含 `SKILL.md`，YAML 的 `name` 与资源名一致，`description` 为非空。 |
| `extension` | `{"type":"prebuilt","targets":{"macos-aarch64":"resources/native/macos-aarch64/libexample.dylib"}}` | 每个键指定桌面平台和架构，值是该平台独立的归档路径。目标机器的构件必须存在。 |
| 任意种类 | `{"type":"global","sha256":"<64 位小写十六进制摘要>"}` | 按种类、名称、版本和 `observed.sha256` 复用本机已安装资源。摘要取自 `rpi package list --scope global`、`rpi skill list --scope global` 或 `rpi extension list --scope global`。 |

`promptTemplate` 使用 `command`、`label`、`text`，在桌面斜杠菜单中填入草稿，`command` 省略 `/`。`settingsPanel` 使用 `title` 和 1–8 个 `{ "label": "…", "text": "…" }` 字段，在插件卡片显示只读内容。扩展的原生命令在 rpi 会话加载后可用，SDK 版本和动态库 ABI 随所支持的 rpi 版本验证。评审示例使用 SDK `0.31.0`，以 rpi `0.35.0` 验证。

v2 的 `ui` 可通过 `sidebar.entries` 在左侧项目导航添加文字入口。支持 `sidebar.rail.actions` 的宿主还可在窗口最左侧图标栏显示 `icon: "clock"`。入口使用 `openPanel` 打开同一插件的 `inspector.tabs` 页签。[定时任务清单](../plugins/job-scheduler/plugin.json)

可在插件目录加入 `panels/component.json`。它的 ID 和版本与插件清单一致，`panels[].entry` 指向 `panels/` 下的 HTML，单个入口上限 64 KiB。打包器收录组件清单和声明的 HTML。会调用宿主能力的面板需要支持交互桥和对应能力的 WorkrPi。[定时任务宿主接入](../plugins/job-scheduler/HOST_INTEGRATION.md)

TAR 上限 32 MiB，最多 512 条记录，清单上限 64 KiB。本仓库打包器从声明的资源和面板收集归档内容。路径使用可移植的 ASCII 文件名，禁止链接、特殊条目、大小写冲突、`..`、GNU/PAX 扩展头及拼接归档。完整字段和路径限制以 WorkrPi 的解析器为准。

## 截图配方与采集

每个插件提交 **3–10 张面向发布页的宣传图**。AI 和维护者从 `plugins/<插件目录>/plugin.json` 的 `screenshotCapture` 字段读取采集配方，将成品 PNG 保存到同一插件的 `screenshots/` 目录。

### 宣传图标准

- **封面**放在第一张，选能直接看出插件用途的真实画面，例如带有演示数据的功能面板或完成一次操作后的结果。缩到约 320 像素宽时，仍应能辨认主要功能和视觉焦点。
- **功能图**每张展示一个场景，优先覆盖入口、关键操作和结果。选择能读懂操作的画面，保留必要的导航或上下文。实际工作流使用终端时，可以展示真实命令和输出。
- **版式**优先使用 16:9 横图，推荐导出为 1920 × 1080。保持同组图片的主题、缩放和留白一致。裁切后应保留关键控件和结果，必要时可使用留白适配画布。文字在原尺寸下应清晰可读。
- **画面**使用实际运行的插件和可公开的示例数据。裁掉无关窗口、通知和调试信息。可以添加简短标题或标注，避免遮挡关键内容。界面、数据和结果以实际采集画面为准。

### 采集步骤

`screenshotCapture.setup` 按顺序写安装后需要完成的准备工作，包括测试项目、演示数据和要启用的原生资源。`screenshotCapture.screenshots` 的每个条目包含 `file`、`alt`、`steps` 和 `expect`。`file` 是 `screenshots/` 中的唯一文件名，使用小写字母、数字和连字符。`alt` 用一行说明画面，最多 200 字符。`steps` 写明从已完成 `setup` 的状态出发，要点击的入口、输入的值和等待条件。`expect` 写明截图前必须看到的文字、界面或结果。单张 PNG 上限 5 MiB。

可直接参考仓库内的采集配方。[评审工作台](../plugins/review-workbench/plugin.json) · [定时任务](../plugins/job-scheduler/plugin.json) · [Agent 群聊](../plugins/agent-group-chat/plugin.json)

1. 在兼容的 WorkrPi 桌面中导入此版本的本地 TAR。按配方的 `setup` 准备独立测试项目，只使用可公开的演示数据。首次还没有 PNG 时，可按下文用 `--target` 生成本地 TAR。
2. 从 `setup` 完成后的状态执行每张图的 `steps`。等实际画面符合 `expect` 后，用桌面自动化工具截取目标窗口。在插件目录下创建 `screenshots/`。macOS 上已通过桌面工具获取窗口 ID 时，在仓库根目录使用以下命令直接保存。将 `work_window_id` 设为目标窗口 ID，`plugin_dir` 设为 `plugins/` 下的插件目录名，`shot_file` 设为当前条目的 `file`。也可按 `Shift+Cmd+4`、空格，再点击目标窗口，将 PNG 移到指定路径。

   ```sh
   screencapture -x -o -l "$work_window_id" "plugins/$plugin_dir/screenshots/$shot_file"
   ```
3. 按宣传图标准裁切并导出 PNG。逐张打开成品，确认内容符合 `expect`，关键文字清晰，画面只含可公开的内容。再以约 320 像素宽预览封面，检查功能焦点是否清楚。缺少桌面、截图权限或目标画面时，记录具体缺项，等实际画面可见后再提交对应 PNG。
4. 提交清单和 PNG。常规构建校验已填写的配方，允许先提交配方，补齐图片后再发布。已有 `screenshots/` 的插件须提供配方声明的全部图片。稳定发行只校验标签指定的插件，要求它提供配方和合格的 3–10 张图。构建校验图片数量和 PNG 文件，视觉质量按宣传图标准验收。

## GitHub 构建

推送到 `main`、提交 PR 或手动触发时，Actions 在 macOS、Linux 和 Windows 的 ARM64 与 x86_64 原生运行器上构建 workspace。各 `cdylib` 需输出在 Cargo 的 `release/` 根目录。macOS 库使用 `.dylib`，Linux 使用 `.so`，Windows 使用 `.dll`。打包器从 `build/native/<平台>-<架构>/<库文件名>` 读取构件，按清单中的 `targets` 路径写入 TAR。

分支和 PR 构建在六个平台全部通过后打包，每个清单生成一个 `<id>-<version>.tar` 和对应 `.sha256`。这些包和已有截图一起进入 Actions 的 `rpi-work-plugins` 构建产物，供官网发现和测试。

## 独立插件发行和 CDN 镜像

推送 `<插件 ID>-v<清单版本>` 标签发布单个插件的稳定版，例如 `agent-group-chat-v0.3.2`。用 `<插件 ID>-v<清单版本>-preview` 发布预览版。标签里的 ID 和版本必须与同一提交中的一个 `plugin.json` 一致。构建产物和 GitHub Release 各包含该插件的一份多平台 TAR、`.sha256`、安装索引、截图索引和已提供的 PNG。稳定版要求截图齐全，预览版允许先发布安装包。发布前校验资产的 SHA-256，并与 GitHub 草稿中的文件逐一核对。归档有改动时递增插件清单版本。

独立发行的下载路径为 `/releases/download/<tag>/<id>-<version>.tar`。已有安装客户端继续使用 `/releases/latest/download/plugin-index.json` 中的旧版目录。独立 Release 不更新该入口。稳定版资产在配置 RustFS 后自动镜像到对应标签的版本路径，并通过 HTTPS 回读校验。提供 `RPI_RUSTFS_ENDPOINT`、`RPI_RUSTFS_BUCKET`、`RPI_RUSTFS_ACCESS_KEY`、`RPI_RUSTFS_SECRET_KEY` 后可从 `main` 手动触发工作流，填写 `cdn_release_tag` 补传已发布的稳定版本。`RPI_CDN_BASE_URL` 可覆盖公开 CDN 入口。

### 公开截图目录

先从安装目录 `plugin-index.json` 读取 `releaseTag`。使用同一来源的版本目录取得 `plugin-screenshots.json`，按插件 `id` 和 `version` 找对应条目，再把每张图的 `file` 拼到该版本目录。GitHub 和 CDN 使用相同的相对路径。

| 来源 | 版本目录 |
| --- | --- |
| GitHub | `https://github.com/pi-rust/rpi-plugins/releases/download/<releaseTag>/` |
| CDN | `https://assets.bigfisharc.cn/rpi-plugins/releases/download/<releaseTag>/` |

例如标签 `review-workbench-v0.1.2` 的第一张 CDN 截图地址为 `https://assets.bigfisharc.cn/rpi-plugins/releases/download/review-workbench-v0.1.2/review-workbench-0.1.2-screenshot-01.png`。CDN 以 `image/png` 提供图片。历史发行没有截图目录时，调用方仍可使用安装目录。

截图目录包含 `schemaVersion`（整数 `1`）、对应发行的 `releaseTag`，以及 `plugins` 数组。每项包含 `id`、`version` 和按显示顺序排列的 `screenshots`。截图条目包含 `file`（`<id>-<version>-screenshot-<两位序号>.png`，从 `01` 开始）、`alt`（替代文本）和 `sha256`（PNG 字节的小写十六进制 SHA-256）。采集步骤存放在源码清单的 `screenshotCapture` 字段。

## 本地构建和导入

以下命令在 Apple Silicon macOS 构建当前示例。其他平台替换 Cargo target、平台键和库名。

```sh
cargo build --release --locked --workspace --target aarch64-apple-darwin
mkdir -p build/native/macos-aarch64
cp target/aarch64-apple-darwin/release/libreview_extension.dylib build/native/macos-aarch64/
python3 scripts/pack.py --target macos-aarch64
```

单平台包的文件名以 `-local.tar` 结尾，仅用于测试。桌面按插件 ID、版本和实际 TAR 摘要判断是否是同一发行件，测试单平台包与正式多平台包时请使用隔离的测试数据。完整包省略 `--target`。

## 安装和升级

桌面先预览并由用户确认，再经本机节点安装和回读原生全局资源，随后写入桌面注册。只包含界面贡献的插件可直接注册。停用或移除桌面插件后，原生资源仍可被其他项目和会话选用。升级插件时递增清单的 `version`。若改变了同名原生资源，先通过 rpi 原生资源管理器处理已有版本和引用，或为新版采用新资源名。若插件继续使用原有资源，可携带相同内容或使用精确的全局引用。
