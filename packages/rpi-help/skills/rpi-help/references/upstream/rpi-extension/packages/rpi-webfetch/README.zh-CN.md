# rpi-webfetch

[English](README.md)

工具 `webfetch` 通过 GET 获取公开 HTTP(S) URL 的文本，需要联网，无需 API 密钥。

## 调用参数

| 参数 | 取值 |
| --- | --- |
| `url` | 必填的绝对 HTTP(S) URL，请使用公开地址并避开 URL 中的凭据和敏感查询参数 |
| `maxChars` | 默认 `20480`，范围为 `256` 至 `50000`，以 Unicode 标量值计数 |

```json
{"url":"https://example.com/","maxChars":2000}
```

## 返回值和限制

- 从 `content[0].text` 解析 JSON，查看最终 `url`、HTTP `status` 和 `contentType`。文本结果提供 `text` 和 `truncated`，二进制结果可返回 `skipped`。获取失败时查看 `details.error` 和 `details.message`。HTTP 4xx 或 5xx 也可能返回正文。
- 响应体上限为 1 MiB，二进制响应同样受限。`maxChars` 只控制提取后保留的文本长度。正文从开头截取，`truncated` 表示提取结果超出预算。
- 工具近似去除 HTML 标签，支持文本、JSON 和 XML。JavaScript 渲染、PDF 提取及续页读取均未实现。
- HTTP 请求超时为 20 秒，最多跟随五次重定向。系统 DNS 预检查在 HTTP 超时计时之外。工具检查初始 URL 和跳转完成后的 URL，拒绝内嵌凭据、localhost 和检测到的本地或私有地址。中间跳转目标可能已被访问，连接使用的地址可能和预检查结果不同。

请求会将 URL 发送给远程服务。网页内容来自外部来源，引用前请核实。
