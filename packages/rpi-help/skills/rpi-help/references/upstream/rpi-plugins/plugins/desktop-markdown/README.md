# Markdown 文件

中文 · [English](README.en.md)

在会话中读取项目 Markdown 文件的行数与大纲，或创建文件后用 WorkrPi 文件面板编辑。

## 功能展示

![项目 README 大纲。 返回文件名、行数和标题。](screenshots/outline.png)

![创建文件结果。 命令报告 release-notes.md 已创建。](screenshots/create-file.png)

![输入区草稿。 输入框显示 /work-markdown show README.md。](screenshots/draft.png)

## 安装和使用

使用 WorkrPi 0.1.37 或更新的兼容版本。在「设置 → 集成 → 资源目录 → 插件」导入此插件的发行 TAR，打开本机演示项目。

启用 `desktop-markdown-native` 后创建新会话。点输入区「Markdown 文件」填入 `/work-markdown show README.md`，也可改成其他项目相对路径。用 `/work-markdown new {"path":"note.md","text":"# 发布笔记"}` 创建文件。

[移植来源与范围](UPSTREAM.md)
