# Token 用量

中文 · [English](README.en.md)

![WorkrPi 的 Token 用量总览显示每日趋势、Token 构成、缓存和费用](screenshots/token-overview.png)

![展开一条会话，查看 Token、缓存、请求数和费用明细](screenshots/token-session.png)

![选择 demo / Cedar 和近 30 天，查看筛选后的汇总与会话](screenshots/token-filter.png)

## 安装

需要 WorkrPi 0.1.39 或更新的兼容版本。通过「设置 → 集成 → 资源目录 → 插件」导入 `token-usage-1.0.2.tar`，确认节点列表和历史用量的读取权限，然后从首页左侧栏打开「Token 用量」。

也可以用同版本的 CLI 安装。

```sh
rpi-work install token-usage-1.0.2.tar \
  --grant-panel desktop.usageNodes --grant-panel desktop.queryUsage
```

- 支持本地日期的近 7、30、90 天，可按已连接节点、供应商和模型筛选。展开会话可查看 Token、缓存、请求和费用。
- 汇总使用节点原始记录。缺少字段时显示 `—`，节点报告的历史覆盖缺口会显示在面板上。
- 趋势按需加载，近 90 天按每 3 天汇总。当前宿主按单个时间段查询，逐段读取可能需要一段时间。查询失败或触及扫描上限时，未覆盖的区间会标出。
- 当前接口提供会话 ID。会话按用量排序。浅色和深色随 WorkrPi 外观切换。
