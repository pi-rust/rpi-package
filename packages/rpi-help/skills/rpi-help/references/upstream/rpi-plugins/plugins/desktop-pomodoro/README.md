# 番茄钟

中文 · [English](README.en.md)

在项目中保存专注、休息计时和已完成轮数。重新打开会话后可查询同一个计时器。

## 功能展示

![专注计时结果。 返回专注阶段及 25 分钟计时状态。](screenshots/focus.png)

![暂停计时结果。 返回暂停状态、专注阶段和剩余时间。](screenshots/pause.png)

![输入区草稿。 输入框显示 /work-focus status。](screenshots/draft.png)

## 安装和使用

使用 WorkrPi 0.1.37 或更新的兼容版本。在「设置 → 集成 → 资源目录 → 插件」导入此插件的发行 TAR，打开本机演示项目。

启用 `desktop-pomodoro-native` 后创建新会话。发送 `/work-focus start 25` 开始专注，`/work-focus status` 查看剩余时间。使用 `/work-focus pause` 暂停，或用 `/work-focus reset` 重置。

[移植来源与范围](UPSTREAM.md)
