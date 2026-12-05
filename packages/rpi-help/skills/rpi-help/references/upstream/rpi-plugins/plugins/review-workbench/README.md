# 评审工作台

中文 · [English](README.en.md)

在 WorkrPi 会话中拟定代码评审计划，或用原生扩展查看评审清单。

## 功能展示

![原生代码评审清单。 输入区显示评审清单和四项完整检查内容。](screenshots/review-checklist.png)

![评审计划草稿。 输入框显示含预期行为、边界条件及回归测试的草稿。](screenshots/review-draft.png)

![评审模板入口。 菜单可见「拟定评审计划」，草稿显示 /review-plan。](screenshots/review-menu.png)

## 安装和使用

使用 WorkrPi 0.1.38 或更新的兼容版本。在「设置 → 集成 → 资源目录 → 插件」导入评审工作台的发行 TAR。安装需要本机 rpi 节点就绪。

- 在输入框选择 `/review-plan`，把预期行为、边界条件和回归测试的要求填入草稿，再补充当前改动。
- 在本机项目的资源配置中按需启用评审 Package、Skill 和 `review-workbench-extension-0-1-2`。在已加载扩展的会话中运行 `/review-checklist`。

[仓库发行](https://github.com/pi-rust/rpi-plugins/releases)
