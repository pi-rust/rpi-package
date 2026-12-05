# rpi-mcp-core

[简体中文](README.zh-CN.md)

Caller-owned MCP client runtime for Rust embedders. `McpRuntime` owns
connection lifecycle, request correlation, cancellation, resource subscriptions
and transport bounds for stdio and Streamable HTTP. The five-tool native
extension uses this runtime and owns plugin registration and host result
formatting. [Native extension](../rpi-mcp-adapter/README.md)

Use `list`, `call` and `resources` with explicit `CoreRequestContext` for
config-file or direct URL targets. Use `ConfiguredStdio` or `ConfiguredHttp`
for in-memory tools-only targets that require explicit catalog discovery before
calls. Both paths use blocking methods with caller-supplied `Control`. The
runtime owns the underlying transports.

## Ownership and request context

Each `McpRuntime` owns its connection registry, resource subscriptions and queued
updates. Two runtimes remain independent even with identical configuration paths,
server names and scope strings. Share an instance with `Arc<McpRuntime>` when
needed; `McpRuntime` itself is deliberately not `Clone`.

```no_run
use rpi_mcp_core::{Control, CoreRequestContext, McpRuntime};
use serde_json::json;

let runtime = McpRuntime::new();
let context = CoreRequestContext {
    scope: "session:example".into(),
    cwd: std::env::current_dir()?,
};
let catalog = runtime.list(
    &context,
    &json!({"configPath":".rpi/mcp.json", "server":"docs"}),
    &Control::default(),
)?;
let result = runtime.call(
    &context,
    &json!({"configPath":".rpi/mcp.json", "server":"docs",
            "tool":"lookup", "arguments":{"query":"ownership"}}),
    &Control::default(),
)?;
# let _ = (catalog, result);
# Ok::<(), Box<dyn std::error::Error>>(())
```

The embedding caller supplies scope and cwd. Core does not interpret `__rpi`,
read the SDK session environment, or remember an ambient active session. Relative
config paths resolve against the supplied cwd; configured relative server cwd
resolves against the config file. Convenience `*_from_config` instance methods
use the default library scope and process cwd; use the context-bearing methods
when managing multiple sessions.

`shutdown_connections()` cancels and drains the instance's current connections;
the instance can subsequently reconnect. It is not a permanent admission barrier
against other callers opening new keys concurrently. Dropping the final runtime
owner cleans up its process trees, pipe workers and notification dispatchers.
Closing one instance does not shut down another. Tool calls are never replayed
automatically after a connection failure.

## In-memory stdio targets

Embedders can supply validated configuration without reading or writing an MCP
config file. `ConfiguredStdio::new(&context, server_name, config)` freezes a
`StdioServer`, requires an explicit absolute context cwd, and uses it when the
server has no cwd. An explicitly configured cwd must also be absolute. Scope,
server name, command and environment keys must be nonblank; arguments and
environment values may be empty or whitespace. All must be NUL-free;
environment keys cannot contain `=`. Disabled targets and timeouts
outside 1–300 seconds are rejected. Errors never echo configuration values.
Targets are `Clone`, deliberately not `Debug`, and do not retain a runtime.

```no_run
use rpi_mcp_core::{ConfiguredStdio, Control, CoreRequestContext, DiscoveryLimits,
                   McpRuntime, StdioServer};
use serde_json::json;
let context = CoreRequestContext {
    scope: "session:stdio-example".into(), cwd: std::env::current_dir()?,
};
let config: StdioServer = serde_json::from_value(json!({
    "command": "my-mcp-server", "args": ["--stdio"], "timeout": 30
}))?;
let target = ConfiguredStdio::new(&context, "docs", config)?;
let runtime = McpRuntime::new();
let control = Control::default();
let discovered = runtime.discover_stdio(&target, DiscoveryLimits {
    max_tools: 128, max_catalog_bytes: 256 * 1024,
}, &control)?;
let result = runtime.call_stdio(&target, "lookup", json!({"query":"ownership"}), &control)?;
# let _ = (discovered, result);
# Ok::<(), Box<dyn std::error::Error>>(())
```

Discovery applies tool-count and serialized UTF-8 catalog-array byte bounds
before accumulating each tool, across all pages. Unknown tool fields count
against the byte budget; array brackets and commas count too. The existing
100-page / 16384-tool ceilings and repeated-cursor checks still apply. Duplicate
original names and schemas without explicit `"type":"object"` are rejected.
Original MCP names may contain any nonblank UTF-8 up to 200 bytes; embedders, not
core, map them to native-safe hashed export names.

Calls return the raw MCP result, including structured content and `isError`.
Arguments must be an object. They do **not** issue `tools/list`, reconnect, or
replay. Only successful discovery admits calls to that exact live connection
generation. Retirement, transport failure, config replacement, a different runtime,
or shutdown makes the admission stale; a call fails closed without spawning.
Explicit successful rediscovery is required to admit a future connection.
Clones share admission and serialize discovery/calls; a failed rediscovery clears
their admission. Independently constructed targets do not share admission, even
if they address the same runtime registry key.

The typed key is `[scope,["configured-stdio"],serverName]`, distinct from all
legacy `[scope,stringIdentity,serverName]` keys and free of secret configuration.
Connection lifecycle, bounds and cleanup still use the existing runtime registry.
Legacy config-file/HTTP APIs retain their existing discovery and reconnect
behavior. Typed transport/remote-RPC errors omit server stderr and error payloads,
which can contain credentials. Methods remain blocking and cancellable via
`Control`; the embedding caller owns the total multi-page deadline.

## In-memory Streamable HTTP targets (tools only)

`ConfiguredHttp::new(&context, server_name, HttpServer)` freezes explicit HTTP
configuration without a config file. Like `ConfiguredStdio`, it is `Clone`, not
`Debug`, requires an absolute UTF-8 context cwd and nonblank NUL-free scope/name,
and rejects disabled targets and timeouts outside 1–300 seconds. Its nonsecret
key is `[scope,["configured-http"],serverName]`, separate from stdio and legacy
keys. URL queries and headers may contain credentials; they are not identities.

Use `McpRuntime::discover_http(&target, limits, &control)` to admit a bounded
catalog, then `call_http(&target, tool, arguments, &control)` for raw MCP results.
Clones share frozen configuration and live-generation admission; independently
constructed targets do not. Calls never initialize, requery `tools/list`,
reconnect or replay. Transport/RPC failure, cancellation or HTTP 404 retires the
connection; explicit successful fresh discovery is required before later calls.
An MCP result with `isError` remains a result, not transport recovery.

URLs must be absolute HTTP(S) with a host, no userinfo (including empty userinfo),
fragment, surrounding whitespace or control characters. Query strings are
opaque and potentially secret. Static `Authorization` and custom headers are
supported; names are ASCII HTTP tokens, normalized to lowercase, and duplicates
are rejected case-insensitively before normalization. Empty values are valid;
control characters are not. Reserved transport/framing and hop-by-hop headers
are forbidden: `Host`, `Accept`, `Content-Type`, `Content-Length`,
`Content-Encoding`, `Accept-Encoding`, `Mcp-Session-Id`, `MCP-Protocol-Version`,
`Last-Event-ID`, `Connection`, `Keep-Alive`, `Proxy-Connection`,
`Transfer-Encoding`, `TE`, `Trailer`, `Upgrade`, `Expect`, `Proxy-Authorization`
and `Proxy-Authenticate`.

The typed path disables ambient proxies and redirects. Its strict validation
and no-proxy policy do not change legacy config-file/HTTP APIs. This is trusted
caller outbound authority, **not an SSRF sandbox**: local/private-network HTTP
is allowed. Prefer HTTPS, especially for credentials. The tools-only path uses
POST JSON or POST response-body SSE, not legacy SSE, background GET streams,
resources, prompts, sampling or OAuth/credential refresh.

Cancellation notifications are best effort with a 200 ms request timeout;
closing a connection with a session ID attempts DELETE with a 1-second request
timeout. These are per-connection attempts, not a global hard shutdown bound,
a guarantee of server cleanup, or undo of a remote tool's side effects.

## Resource updates

`take_resource_update_batch(scope)` returns a neutral delivery batch. Iterate
`updates()` to format messages in the embedding adapter. Dropping a batch accepts
or discards it; `retry()` restores only updates whose subscription lifetime and
read revision are still current, subject to the queue limit. A batch holds a weak
reference and does not keep the runtime or its child processes alive.

As in the existing adapter, a scoped take discards updates for other scopes. Use
one runtime per independently served session, or coordinate delivery boundaries
when intentionally sharing an instance. `take_resource_updates(scope)` provides
the non-retrying drain API.

Host custom-message formatting, turn-boundary timing, active-session environment
fallbacks and the decision to retry after a host switches sessions belong to the
embedding adapter, not this crate.

## Existing protocol behavior

- Persistent stdio and Streamable HTTP, initialized notification and negotiated
  protocol/session headers; supported versions: 2024-11-05, 2025-03-26, 2025-06-18.
- Bounded messages (16 MiB), 64 connection entries, 100 tool-discovery pages and
  16384 tools; repeated pagination cursors are rejected.
- Per-request timeouts and cancellation, including connection-lock waits and pipe
  operations. `Control` is caller-controlled; methods are blocking, so async
  embedders must arrange appropriate blocking execution and cancellation.
- Resource list/read/subscribe/unsubscribe, stdio notifications, subscription
  restoration and bounded lifetime-aware delivery retries.
- Redirects disabled for HTTP; failed calls are not automatically retried.

`ClientIdentity` lets an embedding adapter preserve its existing MCP clientInfo
and HTTP User-Agent independently of the core crate version. The legacy adapter
supplies its own name and version.

## Platform boundary and limits

The private `process` module owns OS containment. On Windows it creates a headless,
suspended child, installs a kill-on-close Job Object before resuming, and retains
cleanup ownership through all fallible setup. Unix uses a dedicated process
group. Tree termination does not depend on the leader still running.

The crate forbids unsafe Rust. Windows uses the SDK’s safe process helpers
behind the private process module. Unix uses `nix` for process-group termination.
File leases use `fs2` on both platforms. The public Rust API is independent of
the plugin ABI.

Cleanup depends on OS termination and pipe semantics. Escaped/inherited handles,
failed OS termination and permanently blocked OS I/O do not acquire a hard
shutdown deadline. HTTP resource push remains unsupported. OAuth, sampling,
elicitation and prompts are not implemented. The embedding crate does not activate plugins or extend native RPC by itself.

## Native session integration

`rpi-extcore` uses the in-memory APIs to discover and route MCP tools for a
native session and owns that session’s MCP runtime. `rpi-acp` maps ACP
`mcpServers` into the extcore API. Native rpi owns schema validation, provenance,
result projection and transcript history. ACP formats the resulting native
events for its client. The ACP integration exposes MCP tools.
[Integration contract](../../docs/architecture/extension-core.md#session-owned-mcp-tools-integration)

ACP bounds configuration to 16 servers and 256 KiB. Extcore bounds the native
catalog to 128 tools and 256 KiB, discovery to 30 seconds total, and calls to
45 seconds. It caps active requests and queued reader events at 64 each and
native outcome frames at 1 MiB. Extcore derives each 64-character native export
name from the server and tool names, supplies the runtime scope, and forwards
raw MCP results as `externalToolResult` for native validation. Native reports
an error when it encounters unsupported content.

## Validation

Source fixtures and the three-OS workflow do not prove real-native compatibility.
The separately provenance-gated Windows smoke and retained diagnostic outputs are
described in the [ACP README](../rpi-acp/README.md#mcp-validation-and-native-smoke).
The same README documents restored-workspace preflight, which uses bounded
native metadata through extcore rather than adding protocol policy to MCP core.

```text
cargo test --locked -p rpi-mcp-core -p rpi-mcp-adapter --all-targets
cargo test --locked -p rpi-mcp-core -p rpi-mcp-adapter --doc
cargo clippy --locked -p rpi-mcp-core --all-targets -- -D warnings
```

The core’s HTTP fixtures cover bounded pagination, raw JSON and SSE results,
stale admission after transport failure and cleanup after failed initialization.
An isolated subprocess test checks that the typed API bypasses ambient proxies
and the legacy API can use them. [HTTP fixtures](src/configured_http_tests.rs)
· [Proxy fixture](tests/http_proxy_isolation.rs)

Adapter integration fixtures also exercise core instance isolation, explicit
context, process descendants, failed setup, owner drop and resource-delivery
compatibility. Windows tests cover actual child exit and controlled post-spawn
setup failures; they are not GUI validation or a claim that naturally failing
Win32 APIs were reproduced. Platform-specific runtime checks must be run on the
corresponding platform.
