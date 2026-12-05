# 会话成本

中文 · [English](README.en.md)

汇总当前原生会话分支里记录的请求数、输入和输出 Token，以及已有费用记录。

## 功能展示

![两轮调用的用量与费用。 结果显示两次请求、输入、输出和已记录的 USD 费用。](screenshots/cost-breakdown.png)

![一次调用的用量与费用。 结果显示一次实际调用及对应的用量和费用。](screenshots/single-call.png)

![成本查询草稿。 输入框显示 /work-cost status。](screenshots/draft.png)

## 安装和使用

使用 WorkrPi 0.1.37 或更新的兼容版本。在「设置 → 集成 → 资源目录 → 插件」导入此插件的发行 TAR，打开本机演示项目。

启用 `desktop-cost-meter-native` 后创建新会话。完成一轮交流，再点输入区「会话成本」或运行 `/work-cost status`。费用只取自会话里已经写入的记录。

[移植来源与范围](UPSTREAM.md)
