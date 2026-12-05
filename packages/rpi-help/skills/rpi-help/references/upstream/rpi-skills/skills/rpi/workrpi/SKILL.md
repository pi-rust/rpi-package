---
name: workrpi
description: 编写和排查 WorkrPi 桌面插件。适用于 v2 plugin.json、GPUI 挂载点、Extension／Skill／Package 依赖、TAR 打包和安装更新。处理桌面操作问题时可配合 desktop-docs 工具。
---

# 编写 WorkrPi 桌面插件

1. 先确认目标 WorkrPi 版本。可用时调用 `desktop-docs` 核对当前桌面菜单。维护仓库中的 `docs/guides/work-plugin-spec.md` 和 `examples/work-plugin-ui/plugin.json` 记录完整契约及 11 个挂载点的示例。[插件归档规范](https://github.com/pi-rust/rpi-work/blob/main/docs/guides/work-plugin-spec.md)
2. 用 `schemaVersion: 2` 声明稳定的 `id`、发布 `version`、`name` 和 `engines.work`。按实际测试的 WorkrPi 版本填写 SemVer 范围。同一插件 ID 和版本应对应相同归档字节。
3. 用 `contributions` 声明界面贡献，用 `resources` 声明归档随附或精确复用的原生资源，用 `dependencies` 声明原生资源的兼容版本范围。

## 从一个按钮开始

复制 [最小示例 `plugin.json`](examples/review-draft/plugin.json) 到自己的插件目录，调整 `id`、版本、目标 WorkrPi 版本范围和文本。这个示例在项目会话的输入区添加「起草评审请求」。点击按钮会填入草稿，用户可以编辑后发送。

在包含 `plugin.json` 的目录运行下面的命令。若清单声明随附资源，在归档命令末尾追加 `resources`。

```sh
COPYFILE_DISABLE=1 tar --format=ustar -cf ../review-draft.tar plugin.json
tar -tf ../review-draft.tar
rpi-work install ../review-draft.tar
rpi-work list
```

也可在 WorkrPi 的「设置 → 集成 → 资源目录 → 插件」导入 TAR。安装后打开项目会话，确认按钮出现，再点击核对草稿内容。发布时用同一份清单和归档生成该版本的校验信息。

## 界面贡献

| 位置 | `slot` |
| --- | --- |
| 首页和侧栏 | `home.cards`、`sidebar.entries`、`sidebar.footer.actions` |
| 会话 | `conversation.message.actions`、`conversation.turn.after`、`conversation.tool.result` |
| 右侧面板 | `inspector.tabs` |
| 输入区 | `composer.actions`、`composer.footer.items` |
| 设置 | `settings.menu.items`、`settings.sections` |

- `type: "ui"` 贡献至少包含 `id`、`slot` 和 `title`。`scope` 默认为 `device`，也可设为 `project` 或 `session`。会话三个挂载点和指标使用 `session`。工具结果还需要精确的 `tool` 名称。
- `openPanel` 和 `openSettings` 的 `target` 是同一插件内 `inspector.tabs` 或 `settings.sections` 的贡献 ID。目标须在来源作用域内可用。`insertDraft` 和 `copyText` 接收 `text`，`copyMessage` 用于消息菜单。
- 在 `settings.sections` 中声明 `toggle` 或 `choice`。用 `when` 的 `section`、`field`、`equals` 引用同一插件的开关，控制贡献是否显示。

## 原生资源依赖

在 `plugin.json` 顶层声明 `dependencies`，最多 16 项。`name` 必须与资源目录中的名称一致。

```json
{
  "dependencies": [
    { "kind": "extension", "name": "review-helper", "version": ">=1.2, <2.0" },
    { "kind": "skill", "name": "review-checklist", "version": "^1.0" },
    { "kind": "package", "name": "review-kit", "version": "=2.4.1" }
  ]
}
```

- 同一归档的 `resources` 可提供同类型、同名的依赖，资源的精确版本须在依赖范围内。Package 和 Skill 可使用 `bundled`，Extension 可使用 `prebuilt`。随附 Skill 的 `SKILL.md` frontmatter `name` 须与资源名一致。
- 其余依赖从本机 rpi 全局目录解析。用 `rpi resource list --scope global` 查看类型、名称、版本和 `observed.sha256`。受管理资源的实际摘要须匹配安装记录。旧版原生安装器登记的资源须有可读版本，并在依赖里固定目录报告的 SHA-256。若归档也在 `resources` 声明了这个固定摘要的依赖，须使用 `global` 来源和相同摘要。
- 安装和更新会在处理随包资源前汇总外部依赖错误。依据提示准备相应的全局资源后重试。需要在会话中使用资源时，从项目菜单进入「会话资源配置」按需选择。

## 发布前验收

- 检查 `plugin.json` 位于 ustar 根目录，附带文件均归属于清单声明的资源。
- 在目标作用域验证每项贡献的显示与动作。检查依赖缺失、版本不符和摘要不符时的错误提示，并确认失败更新保留当前注册。依赖满足后重试，确认随包资源已安装且现有全局资源可复用。
