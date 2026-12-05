# rpi-http

[简体中文](README.zh-CN.md)

Start the API-only HTTP/SSE service with the `rpi --http` extension or the
`rpi-http-service` executable. Both use the configuration and router from
[`rpi-httpcore`](../rpi-httpcore/README.md). See [startup](#usage),
[session ownership](#session-boundary) and the
[HTTP client contract](../rpi-httpcore/README.md#authentication-and-compatibility).

## Usage

```bash
rpi install rpi-http
rpi --http --bind 127.0.0.1 --port 3030
rpi --http=/path/to/http.json --port 3031
rpi --http=help
```

The service exposes `/api/v1` and SSE with the shared cookie authentication and
Host/Origin checks. Set `RPI_HTTP_PASSWORD` for access authentication and
`RPI_HTTP_ALLOWED_HOSTS` for allowed Host authorities. The corresponding legacy
`RPI_WEB_*` variables serve as fallbacks. See the
[rpi-httpcore configuration reference](../rpi-httpcore/README.md#standalone-service).

`--http=CONFIG` loads the selected JSON file. Relative JSON paths resolve from
that file, and the plugin forwards the host's `--bind` and `--port` flags as
listener overrides. With `--port 0`, use the address printed after binding.
Choose one service mode per process. `--http` conflicts with `--webserver`,
`--web`, `--server`, `--webui`, `--acp` and `--mcp`.

Run the standalone binary directly or use Cargo from this checkout.

```bash
rpi-http-service --project /path/to/project --rpi-bin /path/to/rpi --port 3030
cargo run --locked -p rpi-http --bin rpi-http-service -- --config /path/to/http.json
```

## Lifecycle and ABI

The extension maps host lifecycle events to the service.

- The plugin declares `{"ownsStdio":true}` and requires normal rpi model
  configuration.
- `SessionStart` starts the service on a dedicated runtime. `SessionShutdown`
  signals it to stop and joins the worker. `StdioLifecycle` reports its exit code.
- The native child host defaults to the running `rpi` executable.

## Session boundary

The HTTP service owns its live session registry and native children. The
Agent session that loaded the plugin has independent runs, dialogs and events.
Point clients that need shared live sessions at the same service instance and
keep a single writer per registry file.

## Distribution

Install the `rpi-http` 0.2.x plugin with `rpi install rpi-http`. The 0.1.x crate
name belonged to the library now published as `rpi-httpcore`. Supported prebuilt
targets are listed in [Cargo.toml](Cargo.toml).

## Verification

`cargo test -p rpi-http -p rpi-httpcore --lib` covers flag adaptation and the
existing HTTP behavior. For a real installed-host ABI smoke, build the library,
set `RPI_NATIVE_BIN` and `RPI_HTTP_EXTENSION`, and run
`node packages/rpi-http/tests/native-smoke.cjs`.
The smoke uses isolated registry/model configuration, checks authenticated API-only
access and the absence of Work routes, makes no model calls, and terminates only
its test process. It does not treat stdin EOF as a service shutdown command.
