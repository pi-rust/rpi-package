# 任务看板

中文 · [English](README.en.md)

把项目任务放入待办、进行中、待验收和已完成四列。每张卡片有项目内稳定编号。

## 功能展示

![看板与任务卡。 看板显示两张任务，第二张处于进行中。](screenshots/board.png)

![新建卡片结果。 返回已添加待办 #1 及任务标题。](screenshots/add-task.png)

![输入区草稿。 输入框显示 /work-tasks list。](screenshots/draft.png)

## 安装和使用

使用 WorkrPi 0.1.37 或更新的兼容版本。在「设置 → 集成 → 资源目录 → 插件」导入此插件的发行 TAR，打开本机演示项目。

启用 `desktop-taskboard-native` 后创建新会话。使用 `/work-tasks add 核对发行版本` 创建卡片，`/work-tasks list` 查看四列。用 `/work-tasks move 1 doing` 移动任务，`/work-tasks show 1` 查看卡片。

[移植来源与范围](UPSTREAM.md)
