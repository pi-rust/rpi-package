# 主题视觉规格（Theme Design v2）

主题是设备的外观设置。共享契约保存配色和视觉规格，客户端按各自的渲染能力消费字段。GPUI 当前应用配色、对话字号、代码块字号和消息行高，并保留其他 v2 视觉字段。

## 使用方式

可直接导入的完整示例：[Codex 阅读](../../examples/themes/codex-reading.json)。

1. 在 GPUI 的「设置 → 外观 → 主题方案」点击「导入主题」，选择 JSON 文件。
2. 导入后立即应用并保存。可以在「主题方案」中切回其他已保存的主题。
3. 「导出主题」保存当前主题定义、明暗模式和密度。

修改示例的 `theme.id` 可以创建独立主题。相同 ID、不同内容会被拒绝，内置主题不能被覆盖。移动端主题切换使用设备内的外观设置。

## 数据格式和兼容

- `kind: "rpi-work-theme"`，`schemaVersion: 1`：旧格式，仅有 `font` / `headingFont` / `shape` 和 palette；继续按原样导入、导出，不静默升级。
- `schemaVersion: 2`：必须包含完整 `theme.design`；`font` / `headingFont` / `shape` 仍是必填的旧兼容描述，但实际视觉值由 `design` 优先决定。
- v1 不能夹带 `design`，v2 不能缺少它，未知版本或未知字段均拒绝。
- GPUI 偏好和自定义主题保存在 `gpui-settings.json`。已保存的有效主题选择在升级后继续使用。

完整字段结构见示例，下面给出 `theme.design` 的规格。

### toolRendering：简单 / 详情

以下记录 v2 字段和旧 Web 界面的呈现方式。GPUI 能解析该字段，并在导出主题定义时保留它。

- **跟随主题**（默认）：使用 `theme.design.toolRendering`；该字段缺省为 `simple`。
- **简单 · Codex 紧凑摘要**：透明、无边框的单行工具名 / 参数摘要 / 状态；长摘要省略，完整内容仍可展开，输出仍可复制。
- **详情 · 当前完整卡片**：保留原来的分层卡片、参数和结果区域。

`theme.design.toolRendering` 仅接受 `simple`、`detailed`，适用于完整 v2 主题；旧 v1 和未包含该字段的 v2 默认简单。简单值在导出时省略，因此旧 v2 示例继续原样往返。修改完整示例并换一个新的 `theme.id`，再设置 `theme.design.toolRendering = "detailed"`，即可让主题默认使用详情，无需引入任意 CSS。

优先级是 **本机明确选择 > 主题默认 > simple**。明确选择随设备外观偏好保存，切换配色仍保留；选择「跟随主题」会移除覆盖。完整主题导出可包含顶层 `preferredToolRendering`，偏好导出使用可选 `toolRendering`，两者均只接受上述两个值，不接受 `null`、对象或任意字符串。完整主题导入没有 `preferredToolRendering` 时回到跟随该主题；旧偏好没有 `toolRendering` 时同样跟随主题。未设置覆盖时不新增导出字段；这些新字段需要本轮更新后的客户端，不能假定已发布的旧二进制可以识别。

下面是可直接导入的**偏好**示例，不是完整主题：

```json
{"schemaVersion":1,"kind":"rpi-work-appearance","preset":"codex","mode":"light","density":"standard","toolRendering":"detailed"}
```

两种模式复用同一个原生 `details` 节点。切换不重新创建工具或丢失展开状态、草稿；取消 / Esc 恢复原设置。工具结果、失败 / 等待状态、计划及 Ask 确认不会被替代或自动确认，也不会触发 Agent 操作。

### typography

| 字段 | 含义 / 单位 | 允许范围 |
| --- | --- | --- |
| `bodyFont` / `headingFont` / `codeFont` | 正文、标题、代码的字体栈 | `system`、`humanist`、`code`、`serif` |
| `scale` | 全局字号倍率 | 0.85–1.5 |
| `bodySize` | 正文基础字号，px | 整数 12–22 |
| `navSize` | 导航基础字号，px | 整数 11–20 |
| `assistSize` | 辅助文本基础字号，px | 整数 10–18 |
| `titleSize` | 工作台 / 弹窗标题基础字号，px | 整数 16–32 |
| `messageSize` | 对话消息基础字号，px | 整数 12–24 |
| `codeSize` | 对话代码基础字号，px | 整数 10–20 |
| `bodyLineHeight` / `messageLineHeight` | 无单位行高 | 1.3–2.2 |
| `bodyWeight` / `headingWeight` | 正文与核心标题字重 | 300–800，步长 50 |

`scale` 与角色字号相乘。其他已有组件的小字号经 `--type-scale` 统一缩放；独立业务语义强调（例如 Markdown strong）不强行变成正文或标题字重。

字体栈为宿主固定值：`system` 使用系统 UI 字体（`system-ui` / macOS `-apple-system`）；`humanist` 优先本机 Inter；`code` 优先 Cascadia Code / SFMono / Menlo / Consolas；`serif` 优先 Georgia / 本机中文衬线字体。各栈均包含 PingFang SC / 微软雅黑等本机中文字体，Windows、macOS、Linux 均无需下载字体。不能填写任意 font-family 字符串或字体 URL。

### geometry

| 字段 | 含义 / 单位 | 允许范围 |
| --- | --- | --- |
| `spacingScale` | 语义间距倍率 | 0.75–1.5 |
| `radii` | xs / sm / md / lg / xl，px | 恰好五个递增或相等的整数，每个 0–32 |
| `controlHeight` | 导航、核心表单/按钮尺寸基准，px | 整数 32–56 |
| `hitSize` | 手机核心操作触控目标，px | 整数 44–64 |
| `borderWidth` | 宿主共享控件/分隔线边框，px | 整数 1–3 |

间距组合为 `space-N = Npx × density-factor × spacingScale`。标准密度的 `density-factor=1`，紧凑为 `.86`。紧凑模式在原规格基础上减少消息基础字号 1px、控件高度 5px，不改写导出主题里的 design。

圆形头像、胶囊、图标尺寸及页面布局宽度属于组件语义，不会因为圆角或间距倍率被任意替换。主题只改变已有语义空间 token 的消费位置，尚未把每一个布局数字都迁为主题字段。

### shadow / motion

- `shadow` 是受控枚举：`none`、`subtle`、`soft`、`lifted`，分别解析为宿主固定阴影；应用于共享弹窗及主要浮层 / composer 表面。焦点反馈独立保留，不能用“无阴影”关闭焦点指示。
- `motion.fastMs` / `normalMs` / `pressMs` 为 0–600 的整数毫秒，快速时长不能大于常规时长。作用于宿主核心按钮过渡、抽屉和弹窗动效。0 表示立即变化。
- 系统 `prefers-reduced-motion: reduce` 优先于主题，禁止主题重新开启动画、过渡或平滑滚动。

## 历史 Web 渲染和可访问性参考

1. 所有 design 字段经强类型反序列化和范围 / 枚举校验，数值规格转换为 CSS 变量，工具展示转换为受控 `data-tool-rendering` 根属性；不接受 CSS 文本、选择器、脚本、URL、事件或远程资源。
2. 手机文本输入字号至少 16px，发送/停止、附件等主要触控目标至少 44px；主题缩放和紧凑模式不能降低安全下限。输入框下方的模型/思考等级选择与能力入口属于辅助工具栏，使用 `--font-assist` 和 32px 高度，状态追踪与统计入口为 28px，避免多层 44px 行挤占对话。统计在标准主题下保持单行，速度明细留在统计弹窗；显式大字号主题继续按语义 token 放大，桌面布局不受影响。
3. 外观弹窗使用正常 flex 底栏，滚动正文和保存/取消操作独立布局，不用固定高度猜测大字号、大触控目标的占用空间。
4. palette 继续检查主要文本与表面对比度至少 4.5:1；未改变成功/失败/diff 的独立语义色。
5. 从自定义主题切回内置主题时清除完整旧 token 集，再应用新规格，不能残留字体、间距、边框或阴影。
6. 保留旧 `message-line-height` token 的标准/紧凑取值；实际消息使用 `reading-line-height`。v2 的两个 token 均来自 `messageLineHeight`。无显式 design 时，原四套主题的实际消息行高仍为 1.55，Codex 使用其专属默认值 1.7；旧 v1 Codex 文档未描述的视觉参数跟随当前内置默认值，显式 design 不受这组默认值覆盖。
7. 组件仍负责响应式布局、图标、业务状态及内容格式。主题不允许导入任意 CSS 来改变组件结构，也不承诺所有业务控件都能脱离布局限制无限放大。
8. 全面屏安全区不属于主题。Web 使用 `viewport-fit=cover`，由 `--app-safe-{top,right,bottom,left}` 读取系统 `env(safe-area-inset-*)`；壳层在 `100dvh` 内统一留出安全区，输入区不重复扣底部，抽屉、上下文面板和弹窗不再预留不存在的 30/34px 标题栏。Android 由原生 content 根按实际系统栏、刘海和 IME Insets 设置一次 padding 并消费 Insets，再让 WebView 填满剩余区域；不能在 CSS 中再写固定状态栏高度。短视口允许输入区内部滚动，避免横屏/键盘遮住底部操作。

9. 工具卡片的状态、参数/结果标记、复制和命令展开操作使用低干扰的 12px 线性图标，简洁/详情模式一致；Codex 工具名降为辅助字号、不加粗。图标保留 `title`、可访问名称及复制反馈，手机操作目标仍至少 44px；真实命令、参数、结果和失败警告不隐藏，也不降低正文阅读字号。
早期手机 WebView 的安全区、键盘和资源菜单验收见 [历史主题指南](https://github.com/pi-rust/rpi-work/blob/2246984681e9185f04d7ac342f195f4b878b78c2/docs/guides/theme-design.md)。

## 开发入口

- [主题契约](../../crates/client/work-viewmodel/src/theme/theme_contract.rs) 定义主题文档、颜色及视觉规格的解析规则。
- [GPUI 桌面设置](../../apps/work-desktop/README.md) 说明主题导入导出和已应用的字段。
- [Flutter 主题测试](../../apps/work-mobile/test/theme_ui_test.dart) 验证移动端主题切换。

按 [测试入口](../../tests/README.md) 运行受影响客户端的测试。原型样式和客户端当前实际消费的字段应分别核对。
