# rpi-langfuse

[简体中文](README.zh-CN.md)

Export native rpi session, model, tool, turn, and compaction observations to Langfuse. The native extension uses OTLP over HTTP JSON and sends the Langfuse v4 ingestion version header. The three model-facing tools work with the same configured Langfuse project.

## Install and configure tracing

```sh
rpi install rpi-langfuse --github pi-rust/rpi-extension
```

Set `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY` for your project. `LANGFUSE_BASE_URL` selects the instance and defaults to `https://cloud.langfuse.com`. Alternatively configure `baseUrl`, `publicKey`, and `secretKey` directly in `.rpi/langfuse.json` or `~/.rpi/agent/langfuse.json`. Use an absolute `RPI_LANGFUSE_CONFIG` to select a file explicitly. Environment values take precedence. `LANGFUSE_TRACING_ENABLED=false` disables configuration loading for tracing and the manual tools.

Traces can contain prompts, model outputs, and tool data. Point the exporter at the intended project, keep credentials outside tool arguments, and review trace content before sharing it.

## Model-facing tools

| Tool | What it does |
| --- | --- |
| `langfuse_score` | Creates a score for `traceId` and optionally `observationId`, or lists one page of scores. |
| `langfuse_prompt` | Reads a named prompt or creates a version with `isActive: true`. The `list` action also requires `name`. |
| `langfuse_trace` | Reads observations for one trace or one page of root observations. `get` takes `id` and requests at most 200 observations. |

A trace lookup takes a query-safe trace ID.

```json
{"action":"get","id":"trace-123"}
```

Tools perform a single HTTP request per invocation. For a timed-out score or prompt write, verify remote state before retrying. Use `cargo test --locked -p rpi-langfuse` for local package tests. The full Chinese reference includes configuration precedence and troubleshooting.

[Tracing diagnostics and tool parameters](README.zh-CN.md#手动工具参数与边界)
