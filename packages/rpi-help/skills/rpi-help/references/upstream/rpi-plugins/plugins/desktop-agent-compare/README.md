# 回复对比

中文 · [English](README.en.md)

在同一个会话里给出共同任务和两套作答要求，当前模型分两次独立运行，工具结果并排记录两个版本。

## 功能展示

![两路实际回复。 工具结果完整显示版本 A 的一句话定义和版本 B 的分支示例。](screenshots/compare-results.png)

![独立运行的输入参数。 工具参数分别显示 task、variantA、variantB 及其实际值。](screenshots/compare-inputs.png)

![回复对比草稿。 草稿显示使用 work_compare_replies 的操作说明。](screenshots/draft.png)

## 安装和使用

使用 WorkrPi 0.1.37 或更新的兼容版本。在「设置 → 集成 → 资源目录 → 插件」导入此插件的发行 TAR，打开本机演示项目。

启用 `desktop-agent-compare-native` 后创建新会话。从输入区选择「回复对比」，填入共同任务和两版要求再发送。例如请解释 Git 分支，A 版用一句话，B 版给一个分支协作例子。

会话需要一个可调用工具的模型，两路独立运行各调用一次当前模型。

[移植来源与范围](UPSTREAM.md)
