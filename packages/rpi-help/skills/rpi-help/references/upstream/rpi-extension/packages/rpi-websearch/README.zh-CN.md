# rpi-websearch

[English](README.md)

工具 `websearch` 使用公开服务查找网页和 GitHub 资料，需要联网，无需 API 密钥。

## 调用参数

| 参数 | 取值 |
| --- | --- |
| `query` | 必填字符串，去掉首尾空白后必须有内容 |
| `source` | `web`、`github` 或 `all`，默认 `web` |
| `limit` | 最多返回的条数，默认 `5`，范围为 `1` 至 `20` |

```json
{"query":"repo:pi-rust/rpi-package is:issue is:open","source":"github","limit":5}
```

- `web` 查询 DuckDuckGo Instant Answer。结果不足时查询英文维基百科，补充最多八条候选。
- `github` 使用公开 REST API 查找仓库、议题和拉取请求。查询恰好为 `owner/repo` 时还会查找发布版本。结果按仓库、议题及拉取请求、发布版本排列，较小的 `limit` 可能截掉后面的结果。
- `all` 从网页结果开始交替合并两个来源，优先按 URL 去重，URL 为空时按标题去重，再应用条数上限。

## 结果和限制

`details` 包含 `query`、`source`、`count`、`results` 和 `failed`。结果通常包含标题、URL、摘要、来源和类型。部分请求失败时可检查 `failed`。DuckDuckGo 的传输或 JSON 解析错误会使 `web` 和 `all` 调用失败。

单次 HTTP 请求超时为 15 秒，一次搜索可能连续发出多个请求。GitHub 有匿名调用频率限制。条数上限只约束结果数量，摘要和响应体没有相应大小上限。

查询会发送给所选的公共服务。引用摘要中的信息前，查阅原始页面。可运行 `cargo test --locked -p rpi-websearch --lib` 检查本地参数和查询解析。
