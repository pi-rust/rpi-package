# 会话便签

中文 · [English](README.en.md)

把当前会话分支的最近文字消息导出为项目内的 Markdown 便签。

## 功能展示

![消息导出结果。 返回已保存两条实际消息及 week-note.md 的项目内路径。](screenshots/export-note.png)

![单条消息导出结果。 返回已保存一条消息及 latest-reply.md 的路径。](screenshots/export-latest.png)

![输入区便签草稿。 输入框显示 /work-note week-note 4。](screenshots/draft.png)

## 安装和使用

使用 WorkrPi 0.1.37 或更新的兼容版本。在「设置 → 集成 → 资源目录 → 插件」导入此插件的发行 TAR，打开本机演示项目。

启用 `desktop-notes-native` 后创建新会话并完成一轮交流。点输入区「会话便签」，或发送 `/work-note week-note 4`，保存最近四条可导出的消息。结果会给出便签的项目相对路径。

[移植来源与范围](UPSTREAM.md)
