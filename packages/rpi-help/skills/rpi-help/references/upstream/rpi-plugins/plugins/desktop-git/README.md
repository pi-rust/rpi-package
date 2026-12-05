# Git 状态

中文 · [English](README.en.md)

在 WorkrPi 会话中检查当前项目的 Git 分支、工作区和暂存区改动、最近提交。

## 功能展示

![当前分支与工作区。 返回 main 分支和未跟踪的文件。](screenshots/worktree.png)

![Git 提交摘要。 显示提交哈希和对应说明。](screenshots/history.png)

![输入区草稿。 输入框显示 /work-git status。](screenshots/draft.png)

## 安装和使用

使用 WorkrPi 0.1.37 或更新的兼容版本。在「设置 → 集成 → 资源目录 → 插件」导入此插件的发行 TAR，打开本机演示项目。

在 Git 项目的会话资源中启用 `desktop-git-native` 后创建新会话。点输入区「Git 状态」并发送草稿，或运行 `/work-git status`。使用 `/work-git log`、`/work-git diff` 或 `/work-git staged` 查看相应信息。所有检查均为只读。

[移植来源与范围](UPSTREAM.md)
