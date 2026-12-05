# RpiWork 插件归档规范

RpiWork 插件是可在桌面安装的 TAR 归档。一份归档可组合工作台界面、原生 Package、独立 Skills 和预构建 rpi 扩展。每项资源可随包携带，也可精确引用本机 rpi 全局目录中已有的版本。只提供界面的归档可以独立安装。

## 快速开始

在仓库根目录打包示例。TAR 内的 `plugin.json` 位于根目录，归档名可自行选择。

```sh
COPYFILE_DISABLE=1 tar --format=ustar -cf review-workbench.tar \
  -C examples/work-plugin plugin.json resources
```

打开桌面「设置 → 集成 → 资源目录 → 插件」，选择「导入插件 TAR」，核对 ID、版本、资源范围和归档 SHA-256，再点「信任并安装」。成功后，插件卡片会显示「如何使用评审工作台」。在任意桌面会话的输入框键入 `/plan-review`，模板会填入当前草稿，编辑后可正常发送。在本机节点的任意项目中，可通过「资源配置」选择已安装的主 Package、独立 Skill 或扩展。现有项目默认配置及会话选择由用户显式修改。[完整示例](../../examples/work-plugin/plugin.json)

在已安装插件卡片中选择「导出 TAR」可保存与安装时字节相同的归档。另一台设备可以通过同一导入入口预览并安装，且会单独确认本机授权。插件设置、设备授权和本地会话数据保存在设备上。旧版安装记录如果缺少原始归档，请重新导入同一份 TAR 后再导出。

## 命令行安装

从 RpiWork Release 下载对应系统和架构的 `rpi-work-cli-*`，解压后把 `rpi-work`（Windows 为 `rpi-work.exe`）放进 `PATH`。从源码也可以运行 `cargo install --locked --path apps/work-cli --bin rpi-work`。CLI 和桌面使用同一设备注册表。

```sh
rpi-work search review
rpi-work install review-workbench
rpi-work install ./review-workbench.tar
rpi-work list
rpi-work update review-workbench
rpi-work update --all
rpi-work remove review-workbench
```

`install`、`update` 和 `remove` 也接受目录或本机注册表中唯一的短名，例如 `review-workbench`。`install` 本地 TAR 或指定源表示信任该来源及插件随附的原生代码。声明原生资源或依赖的 TAR 需要本机已有可用的 `rpi`。CLI 会短时启动同一个本机资源所有者。若桌面或无头节点已占用同一数据目录，请先退出该本机宿主，再执行 CLI 安装或更新。仅含界面贡献且没有原生依赖的插件、查询和移除可以直接运行。已打开的桌面在窗口重新激活时读取注册变更。

更新默认使用安装时记录的目录。`update --all` 会跳过只从 TAR 导入的插件。可用 `update ID --source …` 将这类插件关联到发行源，或用 `install ./new-version.tar` 安装更高版本。更新保留当前启停状态，移除保留可被其他插件和会话使用的全局资源。同名全局资源须通过原生资源管理器处理版本冲突。

### 发行源和 CDN

```sh
rpi-work install review-workbench --source cdn
rpi-work update review-workbench --source github
rpi-work search --source https://mirror.example/plugins/plugin-index.json
```

默认目录为 `https://github.com/pi-rust/rpi-plugins/releases/latest/download/plugin-index.json`。`RPI_WORK_PLUGIN_INDEX_URL` 可设置安装和搜索所用的默认目录。`--source cdn` 默认选择 `https://assets.bigfisharc.cn/rpi-plugins/releases/latest/download/plugin-index.json`，可通过 `RPI_WORK_PLUGIN_CDN_INDEX_URL` 覆盖。`--source github` 始终选用官方 GitHub 目录。显式切换源并校验通过后，后续更新使用新源。

第三方 HTTPS 源提供 JSON 索引。索引含 `schemaVersion: 1` 和 `plugins` 数组，每项提供 `id`、`version`、TAR 字节数 `size` 和小写十六进制 `sha256`。自定义索引可省略 `releaseTag`，TAR 放在索引同一路径，文件名为 `<id>-<version>.tar`。官方源附带 `releaseTag`，CLI 根据该 tag 下载对应的不可变版本路径。下载后核对大小、SHA-256、归档身份、版本和 Work 兼容范围，再安装。

## 归档和清单

使用未压缩的 POSIX ustar。文件名建议为 `<id>-<version>.tar`。归档上限为 32 MiB、512 条记录，`plugin.json` 上限为 64 KiB。目录条目可省略，由文件路径推导。除 `plugin.json` 外，每个文件须归属一个声明的资源或桌面富面板。路径按 `/` 分段，最多 12 层、共 160 字节。每段允许 ASCII 字母、数字、点、下划线和连字符，最多 96 字节，禁止前导点、尾随点和 Windows 保留名。归档拒绝绝对路径、反斜杠、路径穿越、大小写冲突、重复路径、空目录、链接、特殊条目、PAX/GNU 扩展头和拼接归档。文件模式等 TAR 元数据不参与安装。

| 字段 | v1 契约 |
| --- | --- |
| `schemaVersion` | 整数 `1`，标识归档契约。 |
| `id` | 稳定的插件 ID，例如 `review-workbench` 或 `studio.review`。可使用单段或以点分隔的多段，总长最多 64 字节。每段以小写字母开头，允许小写字母、数字和连字符，段末须为字母或数字。 |
| `version` | 插件发布的 SemVer。同一 ID 和版本的发行归档须保持相同字节。 |
| `name` | 用户可见的非空单行名称，最多 120 个 UTF-8 字节。 |
| `engines.work` | 适用桌面版本的 Cargo SemVer 版本要求，最多 128 字节。例如 `">=0.1.34, <0.2.0"`。版本范围应覆盖作者实际验证的 Work 构建。 |
| `resources` | 最多 16 项，按声明顺序安装。 |
| `contributions` | 最多 8 项，由桌面渲染。 |

两个列表都可省略，归档至少提供一项资源或界面贡献。未知字段、未知类型和宿主版本不兼容会在导入时报告。清单为 UTF-8 JSON。

## 原生资源

每条资源有 `kind`、`name`、`version` 和 `source`。`kind` 取 `package`、`skill` 或 `extension`。`name` 最多 64 字节，使用和清单 ID 分段相同的语法，并遵守原生安装器的名称约束。同种资源名称只声明一次。`version` 是 rpi 记录的精确 SemVer，可与插件发布版本独立演进。

| `source.type` | 其他字段 | 支持的内容 |
| --- | --- | --- |
| `bundled` | `path` | `resources/` 下的目录。Package 使用 `prompts/`、`skills/`、`themes/` 原生布局。独立 Skill 目录包含 `SKILL.md`，YAML 的 `name` 须等于资源名，`description` 须为非空且不超过 1,024 字符。独立 Skill 最多 128 个文件、共 1 MiB，其中 `SKILL.md` 最多 64 KiB。 |
| `prebuilt` | `targets` | 仅用于扩展。键为 `macos-aarch64`、`macos-x86_64`、`windows-aarch64`、`windows-x86_64`、`linux-aarch64` 或 `linux-x86_64`。值为对应 `resources/` 下的 `.dylib`、`.dll` 或 `.so` 文件。导入要求存在本机目标的构件。ABI 和依赖由作者按所支持的 rpi 构建和验证。 |
| `global` | `sha256` | 复用同一 rpi 全局目录中已安装的资源。核对种类、名称、版本和 `observed.sha256`。对于受管理资源，还要求 `recordedDigest` 和实际摘要一致。用于此模式的摘要由 rpi 目录报告，和 TAR 文件摘要或单个文件的摘要用途不同。 |

例如，在清单 `resources` 数组中加入下列原生扩展，并将构建结果复制到对应路径。

```json
{
  "kind": "extension",
  "name": "review-helper",
  "version": "1.0.0",
  "source": {
    "type": "prebuilt",
    "targets": {
      "macos-aarch64": "resources/native/review-helper.dylib",
      "windows-x86_64": "resources/native/review-helper.dll"
    }
  }
}
```

通过 `rpi package list --scope global`、`rpi skill list --scope global` 或 `rpi extension list --scope global` 获取要引用的条目。在和桌面相同的 `RPI_CODING_AGENT_DIR` 环境下使用这些命令。将已安装资源的 `observed.sha256` 填入 `"source": { "type": "global", "sha256": "<64 个小写十六进制字符>" }`。如果目标设备缺少该精确版本或摘要不同，导入会提示冲突。[原生资源与作用域](native-resource-authoring.md)

## 界面贡献项

每项贡献有稳定的 `id`，在插件内唯一，最多 64 字节，使用和清单 ID 分段相同的语法。

| `type` | 其他字段 | 桌面行为 |
| --- | --- | --- |
| `promptTemplate` | `command`、`label`、`text` | 在斜杠菜单显示模板。`command` 不带 `/`，最多 24 字节，使用和 `id` 相同的语法。`label` 最多 120 字节，`text` 最多 4,096 字节。用户选择后填入草稿。内置命令及会话原生命令优先。注册时检查工作台插件之间的命令冲突。 |
| `settingsPanel` | `title`、`fields` | 在插件卡片中显示 GPUI 渲染的只读面板。`title` 最多 120 字节。`fields` 为 1 至 8 个 `{ "label": "…", "text": "…" }`，标签最多 120 字节，正文最多 2,048 字节。 |

标题和标签为非空单行文本，正文可换行。v1 的界面由宿主渲染纯文本，没有脚本、HTML 或自定义宿主动作。[独立 Component Bundle 能力](../architecture/component-composition.md)

## 安装、复用与升级

- 界面注册保存在桌面设备，适用于该设备的全部窗口，包括连接远程节点的窗口。原生安装的目标是运行桌面的本机 rpi 节点。需要原生资源的归档须在该节点就绪时安装，对不同节点分别管理资源。
- 确认安装后，节点先校验归档内容和已有全局资源，再调用 rpi 安装。内带资源遇到同名条目时，只复用来源、版本和实际内容一致的资源。引用其他来源的已安装资源请使用 `global`。存在不匹配的资源时，使用独立资源名，或通过原生资源管理器处理已有资源。
- 原生安装逐项提交。某项失败时，已确认的全局资源保留。导入同一归档可核对并继续。所有资源经 rpi 回读确认后才写入工作台注册。原生扩展安装验证磁盘状态，加载和执行由 rpi 的会话配置决定。安装页面会提示原生扩展所具有的进程权限。
- 导入同 ID、更高版本的归档更新工作台注册，并保留原启停状态。评审工作台从旧 ID 升级时以 `review-workbench` 保存注册。更新失败保留旧注册。已经安装的原生资源可以复用。若同名原生资源需要变更，先通过原生资源管理器检查现有引用，再使用对应的新全局引用，或为新版原生资源采用新名称。
- 停用会隐藏界面贡献，移除会删除工作台注册。全局资源可供其他插件、项目和会话继续使用。需要释放原生资源时，通过资源目录管理，沿用已有的会话引用保护。旧 `gpui-plugins` JSON 清单继续读取，并在插件页显示来源。

归档 SHA-256 可用于和发布者通过可信渠道公布的摘要核对。桌面导入依据用户确认，CLI 安装依据所选发布目录和归档摘要。

## 代码位置

- 归档格式和验证规则在共享 Rust 契约中，供桌面预览与运行时复用。[work-plugin-api](../../crates/foundation/work-plugin-api/src/lib.rs)
- 桌面在 `src/plugins/` 下管理已注册的贡献项、设备存储和插件页。[插件目录](../../apps/work-desktop/src/plugins/mod.rs) · [插件页](../../apps/work-desktop/src/plugins/page.rs) · [设备注册](../../crates/host/work-host/src/plugins/store.rs)
- 桌面通过本机私有控制接口传送预览时的同一份 TAR。节点重新校验，通过现有原生资源管理接口安装和回读。公共节点接口不提供 TAR 安装路由。[私有控制路由](../../crates/transport/work-node-service/src/routes.rs) · [节点安装器](../../crates/node/work-node-runtime/src/workspace/resources/plugin_install.rs)

## 原生资源依赖 v2

v2 清单可在顶层声明 `dependencies`，最多 16 项。每项通过 `kind` 和本机资源目录中的精确 `name` 标识一个 Extension、Skill 或 Package，`version` 使用 Cargo SemVer 范围。`sha256` 可选，填写资源目录报告的 `observed.sha256`。只声明 `dependencies` 的归档也可以安装。

```json
{
  "dependencies": [
    { "kind": "extension", "name": "review-helper", "version": ">=1.2, <2.0" },
    { "kind": "skill", "name": "review-checklist", "version": "^1.0" },
    { "kind": "package", "name": "review-kit", "version": "=2.4.1" }
  ]
}
```

- 同一归档的 `resources` 可以提供依赖，资源版本须满足声明的范围。随包资源和预构建扩展由归档校验覆盖。依赖指定摘要时，同名资源须使用 `global` 来源并指定相同摘要。
- 其余依赖由本机 rpi 全局目录提供。受管理资源须有匹配的安装记录及实际摘要。由旧版原生安装器登记的资源须在依赖中固定摘要，并能从目录读到版本。项目作用域中的同名资源只可用于该项目的原生配置。
- 桌面导入预览会列出依赖。桌面和 CLI 在安装或更新时先验证外部依赖，集中提示缺失、版本不符或摘要不符。需要一同安装的资源应随归档提供，外部依赖可通过原生资源管理器预先安装。归档注册和会话启用是两个操作，按项目和会话的现有资源配置选择要加载的内容。

## 桌面挂载点 v2

使用理解 `schemaVersion: 2` 的桌面与 CLI。v2 可混用原有 `promptTemplate`、`settingsPanel` 与新的 `ui` 贡献项，最多声明 32 项。归档、原生资源和版本约束沿用前面的规范。

```sh
COPYFILE_DISABLE=1 tar --format=ustar -cf review-workbench-ui.tar \
  -C examples/work-plugin-ui plugin.json
```

从「设置 → 集成 → 资源目录 → 插件」导入，或运行 `rpi-work install ./review-workbench-ui.tar`。安装后选择一个项目。首页和侧栏都有评审清单入口，点击后打开右侧页签。打开会话后可以在消息上复制正文用于评审，并用输入区按钮向草稿追加评审请求。设置中的开关会立即影响回合卡和页脚指标。[完整示例](../../examples/work-plugin-ui/plugin.json)

| `slot` | 贡献 | 作用域与要求 |
| --- | --- | --- |
| `home.cards` | 首页和项目欢迎页卡片 | `device` 或 `project` 常用 |
| `sidebar.entries` | 侧栏导航入口 | 需要 `action` |
| `sidebar.rail.actions` | 窗口最左侧图标栏 | 需要 `icon: "clock"` 和 `openPanel` 或 `openSettings`，`title` 用作提示 |
| `sidebar.footer.actions` | 侧栏底部动作 | 需要 `action` |
| `conversation.message.actions` | 消息插件菜单项 | `session`，需要 `action` |
| `conversation.turn.after` | 回合尾部卡片 | `session` |
| `conversation.tool.result` | 工具结果下方卡片 | `session`，`tool` 为精确工具名称 |
| `inspector.tabs` | 右侧页签 | 选中后展示内容 |
| `composer.actions` | 输入区工具栏 | 需要 `action` |
| `composer.footer.items` | 输入区页脚 | 使用 `metric` 时为 `session` |
| `settings.menu.items` | 设置导航动作 | 打开插件设置页或右侧页签 |
| `settings.sections` | 可搜索的插件设置页 | `fields` 支持 `toggle` 和 `choice` |
| `session.row.menu` | 侧栏会话行菜单 | 作用域绑定到用户打开菜单的会话行 |
| `session.title.view` | 会话标题栏的 View 菜单 | 可使用 `sessionMaybe` |
| `inspector.menu` | 插件面板菜单 | 菜单同时提供 Pin，用于把面板停靠在聊天旁 |
| `composer.controls` | 输入区活动控件 | 可打开面板或追加可编辑的草稿 |
| `markdown.code.block` | 聊天 Markdown 代码块 | `workrpi.host` 的 `markdown-code-block` 槽位可以替换或包裹原生渲染 |
| `markdown.code.after` | 聊天 Markdown 代码块下方 | 可用 `tool` 精确匹配代码块语言 |
| `nested.components` | 在子槽位中复用的组件 | 一个组件 ID 可参与多项槽位贡献 |

- `ui` 贡献项必填 `id`、`slot` 和 `title`。`scope` 默认为 `device`，可设为 `project`、`sessionMaybe` 或 `session`。`sessionMaybe` 允许没有项目或会话。空绑定获得首个会话时保留当前实例。随后切换会话或回到空会话时会重新挂载同一项目内的面板。`order` 默认为 `0`，越小越靠前。插件页可隐藏单项并调整排序值。
- `text` 是宿主渲染的纯文本。`metric` 可选 `inputTokens`、`outputTokens`、`contextPercent`。指标缺失时仅在有其他内容可显示时挂载。
- `action` 支持 `openPanel`、`openSettings`、`insertDraft`、`copyText`、`copyMessage`。前两项的 `target` 是同一插件内对应贡献项的 ID，并须在来源作用域内可用。`insertDraft` 和 `copyText` 使用 `text`。`copyMessage` 只可在消息菜单使用，复制用户选中的那条消息。
- `fields` 的 `toggle` 必填 `id`、`label` 和布尔 `default`。`choice` 还须给出非空 `options`，且字符串 `default` 必须在选项中。可用 `when: { "section": "设置贡献 ID", "field": "开关 ID", "equals": true }` 把某个贡献的可见性绑定到本插件的设置开关。
- 首次安装 v2 后，当前 CLI 与桌面使用 `gpui-plugin-archives-v2.json`。原注册文件保留为旧版客户端的回退快照，旧版对该文件的后续修改只影响旧版视图。

### 子槽位与可复用组件

在 v2 的 `slots.declarations` 中声明 `id`、挂载该槽位的 `component` 和 `mode`（`list` 或 `single`）。`component` 是本插件 `ui` 贡献的 ID。在 `slots.contributions` 中声明独立的 `id`、`target: { "owner": "插件 ID", "slot": "槽位 ID" }` 和本插件 `nested.components` 的 `component` ID。同一个组件在多个位置各有自己的挂载实例。

`operation` 可设为 `add`（默认）、`replace` 或 `wrap`。优先级按 `priority` 从高到低比较，相同优先级按插件 ID 和贡献 ID 排序。`single` 仅选最高排名的添加项。选中的替换项代替默认内容和添加项。包裹项按排名从外向内组合。`key` 精确匹配，省略表示只匹配无键实例。组件在连续渲染帧中保留当前实例。关闭对应界面、改变绑定或停用贡献会释放相关实例。

宿主预留 `workrpi.host` 命名空间。预设列表槽位有 `home-cards`、`sidebar-footer`、`composer-controls`、`session-row-menu`、`session-view`、`inspector-menu`、`markdown-code-block` 和 `markdown-code-after`。会话行键为会话 ID，代码块键为围栏语言。其他预设槽位无键。示例中的 `review-notes` 同时用于评审面板和 Rust 代码块。[评审工作台示例](../../examples/work-plugin-ui/plugin.json) · [跨插件添加、替换和包裹示例](../../examples/work-plugin-slot-companion/README.md) · [DSH 的槽位声明与生命周期](https://github.com/deepseek-ai/deepseek-harness/blob/841f76d3c51966375ebed9b25512ebce4ac02079/docs/subsystems/slots.zh.md#声明与生命周期)

### 插件配置和启用引导

`settings.sections` 声明的字段保存在设备上，以插件、设置区和字段 ID 区分。插件可以使用清单的 `onboarding` 字段。`text` 提供引导说明，`settings` 指向该插件的设备级设置区。启用的插件在管理页显示引导及配置入口。关闭引导后会记住选择。

### 开发归档热重载

启动桌面前把 `RPI_WORK_PLUGIN_DEV_ARCHIVE` 设为本地 TAR 的绝对路径。桌面会检测归档更新，重新校验并重载同一来源的开发插件，已打开的同 ID 面板会更新。开发归档支持声明式 UI 和不请求宿主能力的客户端模块。需要原生资源或面板权限的插件使用常规导入和确认流程。可用 `RPI_WORK_CONFIG_DIR` 指定隔离的绝对配置目录，桌面和 CLI 使用相同位置。开发期间可在插件管理页停用贡献，原位替换 TAR 会保留停用状态。移除 TAR 会卸载该来源的开发插件。

## 右侧富面板

v2 插件可在 TAR 内附上 `panels/component.json` 和它引用的 UTF-8 HTML。组件清单沿用 Component Bundle schema 1，`id` 和 `version` 须与 `plugin.json` 一致，版本采用三段数字格式（如 `1.0.0`）。每个面板使用 `slot: "inspector.tabs"` 和 `protocol: 1`，`id` 对应同插件的页签贡献，`entry` 相对于 `panels/`。最多 16 个面板，每个 HTML 入口最多 64 KiB，组件 Bundle 的 UTF-8 JSON 编码最多 2 MiB。没有动作或客户端模块的富面板使用原生排版。桌面组件清单禁止声明 `runtime`。

```sh
COPYFILE_DISABLE=1 tar --format=ustar -cf review-workbench-panel.tar \
  -C examples/work-plugin-rich-panel plugin.json panels
rpi-work install ./review-workbench-panel.tar
```

选择项目后，从首页的评审卡片或右侧页签打开面板。桌面按需把 HTML 投影为原生标题、列表、表格、代码及格式化文字。有序列表默认从 1 开始，也支持非负整数 `start`。链接和图片只显示文字，脚本、样式和表单不参与渲染。页签继承贡献的作用域、可见性和排序。文档缺失、读取失败或没有可见内容时，显示贡献里的 `text`。同一归档的更新和移除会随注册变更替换或释放面板内容。[富面板示例](../../examples/work-plugin-rich-panel/panels/component.json)

### 交互式面板

在 `panels/component.json` 的 `actions` 中把动作 ID 映射到能力。一个 Bundle 的所有页签共享这组声明。交互式页签可使用 `device`、`project`、`sessionMaybe` 或 `session` 作用域。设备级及可选会话页签可在未选择项目时打开。草稿和通用节点动作需要项目或会话绑定。

| 能力 | 调用参数与效果 |
| --- | --- |
| `desktop.insertDraft` | `{ "text": "…" }`，向当前编辑中的草稿追加最多 4096 字节的文本，返回 `{ "inserted": true }`。用户可编辑草稿并自行发送。 |
| `desktop.usageNodes` | `{}`，返回本机和当前已连接远程节点中可查询的 `{ id, name }` 列表。 |
| `desktop.queryUsage` | `{ "nodeId": "…", "startMs": 0, "endMs": 1 }`。时间为 Unix 毫秒，包含起点，排除终点。返回按会话、供应商和模型汇总的 `sessions`，以及 `incompleteSessions`、`skippedRecords`、`truncated`。会话行使用 `sessionId`、`projectId` 和 `requests`，以及有记录的 `provider`、`model`、`input`、`output`、`cacheRead`、`cacheWrite`、`totalTokens`、`cost`。 |
| 节点能力，例如 `node.sharing.read` | 使用能力定义的 JSON 参数。宿主通过当前节点已有的组件目录选择启用且获准提供该能力的组件，沿用节点认证与本机限制，并核对调用时的组件摘要。节点须支持带摘要的组件调用。 |

#### 实时宿主投影

每个订阅需要在组件清单中声明并单独授权。动作接受 `{ "subscribe": true }` 并返回当前 `{ field, value, subscribed }`。传入 `{ "subscribe": false }` 可读取当前值并结束该字段的订阅。值变化时，端口收到 `{ type: "hostState", field, value }`。投影仅来自当前窗口。订阅随面板关闭或授权撤销结束。

| 能力 | `field` | 投影 |
| --- | --- | --- |
| `desktop.observeSession` | `session` | 当前 `id`、`projectId`、标题、活动状态和归档状态。未选会话时为 `null`。 |
| `desktop.observeWorkspace` | `workspace` | 当前窗口的连接状态、当前节点 ID 和当前项目的 ID、名称。 |
| `desktop.observeChat` | `chat` | 当前已加载会话最近最多 12 条用户或助手消息，包含 `id`、`role` 和截至 768 字节的 `text`。 |
| `desktop.observeInput` | `input` | 当前草稿的 `text` 和 `truncated`，最多 4096 字节。 |
| `desktop.observeTheme` | `theme` | 当前主题 ID、明暗模式和颜色，格式与普通主题消息一致。 |

`desktop.` 命名空间由桌面宿主保留。`localOnly: true` 要求当前面板绑定本机节点。桌面按当前导航计算节点、项目和会话，组件请求只携带动作 ID 和参数。作用域由对应的 `inspector.tabs` 贡献声明。

导入时，确认按钮会为当前 TAR 的 SHA-256 授权预览列出的全部能力。安装新摘要时重新确认。CLI 对每个能力传入一次 `--grant-panel`，批量更新只处理无需重新授权的插件。

```sh
COPYFILE_DISABLE=1 tar --format=ustar -cf review-workbench-interactive.tar \
  -C examples/work-plugin-interactive-panel plugin.json panels
rpi-work install ./review-workbench-interactive.tar \
  --grant-panel desktop.insertDraft --grant-panel node.sharing.read
```

在支持交互宿主的桌面选择项目，从首页卡片或右侧的 **Review actions** 页签打开示例。面板的两个按钮分别写入草稿和读取当前节点共享状态。[可安装示例](../../examples/work-plugin-interactive-panel/panels/review.html)

面板文档在隔离 iframe 中运行。允许归档内的内联脚本、内联样式、打包客户端模块和 `data:` 图片。页面向 `parent` 发送 `{ type: "rpi-component-ready", protocol: 1 }`，从 `rpi-component-init` 消息的 `ports[0]` 取得专用端口。向端口发送 `{ type: "call", id, action, arguments }`，等待 `{ type: "result", id, value }` 或 `{ type: "result", id, error }`。请求 ID 最长 64 字节，字符为 ASCII 字母、数字、下划线和连字符。最多 8 个待处理请求，每次参数最多 16 KiB，节点结果最多 64 KiB。面板脚本应处理错误，使用 `textContent` 显示用户或节点返回的字符串。

握手后和 WorkrPi 主题变化时，端口会收到 `{ type: "theme", id, mode, values }`。`id` 是主题 ID，`mode` 为 `light` 或 `dark`，`values` 提供 `--bg`、`--card`、`--fg`、`--muted`、`--line` 和 `--accent`。面板可用它们更新自己的 CSS 自定义属性与 `color-scheme`。

用量查询读取节点已经保存的原生助手记录和活动会话的历史。费用使用记录中的金额。某项用量缺少原始字段时，该会话与模型的汇总会省略该项。旧协议记录、无法归属的数据和扫描上限会反映在结果的覆盖字段中。[Token 用量示例](../../examples/work-plugin-token-usage/README.md)

关闭页签、窗口失焦或停用插件会撤销当前面板桥。严格会话页签在绑定变化时撤销面板桥。可选会话页签在当前工作区获得首个绑定时保留面板桥。更换归档或移除插件会使旧授权失效。插件设置的「撤销面板授权」会保留插件贡献并切换到纯文本。再次导入归档可重新授权。已经由节点接收的动作可完成，关闭面板会丢弃返回值。交互渲染不可用或载入失败时显示贡献的 `text`。

#### 客户端模块和包内资源

`panels/client.json` 可为 HTML 入口增加一个 ES 模块及命名资源。每个入口和它的内联模块、资源合计最多 64 KiB。模块应预先把依赖打包为单个 UTF-8 `.mjs` 文件，随 TAR 放入 `panels/client/`。宿主在隔离文档中加载它，不为它提供文件系统或网络加载接口。文本、JSON 和 CSS 以字符串提供，PNG、GIF、JPEG 及 WebP 以可用于 `<img>` 的数据 URL 提供。模块通过 `globalThis.workPluginAssets` 访问同一入口的资源。

```json
{
  "usage.html": {
    "module": "client/usage.mjs",
    "assets": { "labels": "client/labels.json" }
  }
}
```

macOS 使用 WKWebView，Linux X11 使用 WebKitGTK，Windows 使用 WebView2。无法建立隔离宿主时使用声明式文本回退。

Windows 安装 WebView2 Runtime 后，可从仓库根目录运行以下回归。测试在临时设备配置中导入示例 TAR，以独立 Win32 窗口加载正式 WebView2 面板，检查调用、授权撤销和握手超时通知。

```powershell
cargo test --locked --manifest-path apps/work-desktop/Cargo.toml --test panel_windows_smoke
```

macOS 可运行原生桥回归，检查沙箱隔离、端口握手、动作往返、超时和释放。

```sh
scratch=$(mktemp -d "${TMPDIR%/}/work-plugin-panel.XXXXXX")
xcrun clang -fobjc-arc -I apps/work-desktop/src/plugins \
  tests/e2e/verify-desktop-plugin-panel.m -framework AppKit -framework WebKit \
  -o "$scratch/verify"
"$scratch/verify" apps/work-desktop/src/plugins/panel_bridge.js
"$scratch/verify" apps/work-desktop/src/plugins/panel_bridge.js --no-handshake
```

Linux 原生桥回归需要 Xvfb、GTK 3 和 WebKitGTK 4.1 的开发库。从仓库根目录运行以下命令，可验证隔离、主题、宿主事件、请求边界和 X11 焦点归还。

```sh
scratch=$(mktemp -d "${TMPDIR:-/tmp}/work-plugin-panel.XXXXXX")
cat > "$scratch/Cargo.toml" <<EOF
[package]
name = "work-plugin-panel-linux-test"
version = "0.0.0"
edition = "2024"

[[bin]]
name = "verify"
path = "$PWD/tests/e2e/verify-desktop-plugin-panel-linux.rs"

[dependencies]
gdkx11 = "0.18"
gtk = "0.18"
javascriptcore = { package = "javascriptcore-rs", version = "=1.1.2" }
raw-window-handle = "0.6"
serde = { version = "1", features = ["derive"] }
serde_json = "1"
tempfile = "3"
webkit2gtk = { version = "=2.0.1", features = ["v2_40"] }
wry = { version = "=0.53.5", default-features = false, features = ["os-webview", "x11"] }
x11rb = "0.13"
EOF
xvfb-run -a cargo run --manifest-path "$scratch/Cargo.toml" --bin verify
```
