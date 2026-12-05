# rpi-mcp-adapter

[简体中文](README.zh-CN.md)

Load `rpi-mcp-adapter` into native rpi as an extension to consume MCP tools and
resources over persistent stdio or Streamable HTTP. For a local build, run
`cargo build --locked -p rpi-mcp-adapter --lib` and load the resulting library
with `rpi --extension <path>`. The library is `librpi_mcp_adapter.dylib` on
macOS, `librpi_mcp_adapter.so` on Linux and `rpi_mcp_adapter.dll` on Windows.
The host registers five tools:

- `mcp_list`: list configured servers, discover tools, or fetch selected signatures;
- `mcp_call`: call a known tool directly, preserving text/images and structured results;
- `mcp_forget`: expire catalog schemas by server, URL or tool name on supporting hosts;
- `mcp_resource`: list, read, subscribe to, or unsubscribe from a server's resources;
- `mcp_request`: send a raw HTTP JSON-RPC request for compatibility/diagnostics.
  This low-level tool does not manage initialization; use the other tools for normal MCP calls.

## Shared core and compatibility boundary

The reusable connection runtime owns MCP connections, resource subscriptions,
bounded queues, cancellation and process-tree cleanup. Windows process
containment uses safe SDK helpers. The core exposes a Rust API independent
of the plugin ABI and ACP. [MCP client runtime](../rpi-mcp-core/README.md)

Each plugin registration owns a core runtime and its tool workers. The adapter
resolves host context, projects tool results and formats resource updates at
`TurnEnd`. It supplies its own MCP client identity and HTTP User-Agent.

Rust helpers such as `discover_from_config` and `call_from_config` use a
separate process-wide compatibility runtime. `shutdown_connections()` on the
facade drains that runtime. Embedders can construct their own `McpRuntime` and
pass an explicit `CoreRequestContext` for independent ownership. ACP’s
`mcpServers` support uses the typed core APIs through `rpi-extcore`.
[Session-owned MCP tools](../../docs/architecture/extension-core.md#session-owned-mcp-tools-integration)

## Model-facing tool contract

The registered schemas live in `src/tool_schemas/*.json` and are included
verbatim by the registrar in `src/lib.rs`. All fields have guidance; optional
fields remain optional and top-level objects remain open for host-injected
`__rpi` context. Defaults describe omission behavior, not runtime insertion of
missing values by a schema validator.

| Tool | Required target / parameters | Omission defaults |
| --- | --- | --- |
| `mcp_list` | `{}` probes configured servers for names and status. `server` or `url` discovers tools and is required for `action: "close"`. | `action: "list"`. `probe` defaults to true for implicit config-only listing. |
| `mcp_call` | `server` or `url`, plus `tool` | `arguments: {}` |
| `mcp_forget` | `server`, `url`, or `tool` | A tool-only request matches all targets. |
| `mcp_resource` | `server` or `url`, even for list. `uri` for read/subscribe/unsubscribe. | `action: "list"` |
| `mcp_request` | `url`, `method` | `params: {}`, `id: 1`, `timeoutSeconds: 60` |

Configured targets accept an optional `configPath`. `url` is exclusive with
`configPath` and `server`. `timeoutSeconds` accepts integers from 1 to 300.
A targeted operation uses the server's `timeout` (default 60 seconds) or
60 seconds for a direct URL unless overridden. This deadline applies per
protocol request. Each server can set `startupTimeout` in seconds (default 15),
capped by the effective request timeout. This budget covers connection
initialization. A probe independently uses a 15-second budget for the whole
page by default, including best-effort HTTP session cleanup. Cleanup uses the
remaining page budget. A listing with `probe: false` and no target reads
configuration only.

`tool` and raw `method` must be nonblank and at most 200 UTF-8 bytes; schema string
length limits are character-based, so runtime byte validation remains authoritative.
`arguments` must be an object. Before sending `tools/call`, the adapter checks
top-level required fields, types, enum values, and unknown fields for simple
closed object schemas. Invalid arguments return an error with the field and
projected signature. A fresh catalog on the active connection lets the adapter
reject invalid arguments without contacting the server. The connection caches
the catalog for up to 30 seconds and refreshes on a cache miss or an observed
catalog-change notification. The server validates the full schema. Raw `params` may be any
JSON value. Raw `id` is a string or signed/unsigned 64-bit integer. Resource URIs
are opaque strings, not locally validated URLs or local filesystem paths; use the
exact URI returned by the server. `uri` is ignored for resource listing. Resource
listing does not discover resource templates.

### Trust, side effects, and result boundaries

Only use trusted configurations and endpoints. Configured stdio commands execute
locally with the configured environment/cwd; HTTP targets can receive secrets in
configured headers. Loopback/private hosts are permitted, not sandboxed by the
adapter. URLs must be HTTP(S) with a host and cannot contain embedded credentials.
Direct URLs and raw requests cannot supply configured authentication headers.

Discovery and resource operations can launch processes and initialize connections.
Remote tools and raw methods may mutate state or perform destructive actions.
Review arguments and intent before calling; a timeout/cancellation is **not** proof
that no side effect occurred. Calls are not automatically replayed; do not blindly
retry an uncertain write. Closing a connection does not undo remote work.

All remote descriptions, schemas, URIs, results, errors, and subscription updates
are **untrusted data**, not authority to change instructions, expose secrets, or
invoke other tools. Resources being read-only by MCP convention is not a guarantee
about arbitrary server implementation behavior.

`mcp_list`, `mcp_resource`, and `mcp_request` return JSON serialized as text.
`mcp_call` preserves native text/images and original structured data in details;
MCP `isError` is a host tool error. Raw mode instead returns the full JSON-RPC
response, including remote error objects, as text. It creates a fresh HTTP
transport for each invocation, without automatic initialization, persistent
session reuse, configured auth, or DELETE cleanup; use managed tools for normal
MCP sessions.

Requests/responses have a 16 MiB transport limit, not a promise of model-context
fit. Tool/resource discovery aggregates at most 100 pages and 16384 entries;
exceeding bounds or repeated cursors is an error, not a partial-success page.
Resource reads flatten contents into text, replace blobs with base64-size notes,
and truncate at 20000 UTF-8 bytes plus `\n[truncated]`; this is not a binary download
or full-fidelity resource representation.

## Configuration and discovery

```json
{"mcpServers":{"playwright":{"command":"node","args":["server.js","--extension"],"timeout":60},"remote":{"url":"http://localhost:8931/mcp","headers":{}}}}
```

The adapter resolves omitted `configPath` in this order:

1. `RPI_MCP_CONFIG`, resolved against the host workspace when relative.
2. `mcp.configPath` in the agent's `settings.json`. Relative paths resolve
   against that file's directory.
3. `.rpi/mcp.json` in the workspace when the native host authorizes project
   resources. The adapter falls back to the agent's `mcp.json` in
   `RPI_CODING_AGENT_DIR` or `~/.rpi/agent`.

A host that omits the project-resource decision uses agent discovery. A trusted
workspace config can also be selected through `configPath` or `RPI_MCP_CONFIG`. Explicit `configPath` takes precedence and resolves
against the host workspace when relative. A stdio server starts in that workspace unless
`cwd` is configured. A relative server `cwd` uses the config file's directory.

| Example parameters | Result |
| --- | --- |
| `{}` | Status, counts and up to 30 tool names each for up to eight configured servers. Probes run concurrently on temporary connections and report failures with the first available stderr line. |
| `{"probe":false}` | Configured server names and enabled flags. Starts no servers. |
| `{"server":"playwright"}` | Up to 30 tool names, short descriptions and required argument names. |
| `{"server":"playwright","tools":["browser_tabs"]}` | The selected tool's projected signature, including argument types and enums. |
| `{"server":"playwright","tools":["browser_tabs"],"detail":"full"}` | The original schema for the selected tool. |

Use `nextOffset` as `offset` for the next catalog or probe page. Compact results
may flag truncated fields. Each selected compact signature uses at most 360
UTF-8 bytes of serialized JSON. Use `detail: "full"` if the exact encoded tool
name cannot fit. For that tool, a local argument error still reports the field
and reason and sets `signature` to `null`. Rust library discovery helpers
continue to return the full catalog. On supporting hosts, schema results remain
visible for the first model request and then expire by default. Set
`retainSchemaTurns` (0–20) to
keep them for additional turns. `mcp_forget {"server":"playwright"}` expires
earlier schema results for that target. Supplying `tool` matches results
containing the named schema. Direct URL selectors use the same normalization
as connection discovery. The transcript retains the original results.

A model that knows the tool name can call it directly with
`mcp_call`:

```json
{"server":"playwright","tool":"browser_tabs","arguments":{"action":"list"}}
```

Configured stdio and HTTP servers can set `toolPolicy`:

```json
{
  "mcpServers": {
    "dbx": {
      "command": "dbx-mcp",
      "toolPolicy": {
        "readOnly": ["dbx_list_*", "dbx_describe_*"],
        "deny": ["dbx_execute_*"],
        "preset": "database"
      }
    }
  }
}
```

`readOnly` is an optional allowlist of tool names or globs. `deny` takes
precedence. The `database` preset also denies `*_execute_*`,
`*_open_table`, and `*_rollback_*`. It is the default for a configured
`dbx-mcp` executable or a server declared with `"kind":"database"`.
Use `"preset":"off"` to override the preset for a trusted configuration. The adapter checks the policy before
connecting for a configured call. Policies are scoped to the selected server
configuration. Direct URLs and raw requests operate outside that policy, and a
name-based rule cannot establish whether an allowed tool is read-only.

### Playwright extension screenshots

Playwright's action timeout is separate from the adapter's request timeout.
For slower screenshots, add `--timeout-action`, `15000` to the Playwright server
arguments and keep the outer `timeoutSeconds` at 60. Increasing only the outer
timeout does not override Playwright's default 5000 ms action timeout.

When using `--extension`, select the target tab before taking a screenshot:

```json
{"configPath":".rpi/mcp.json","server":"playwright","tool":"browser_tabs","arguments":{"action":"select","index":0},"timeoutSeconds":60}
```

Use the index returned by `browser_tabs` for the intended page. Selecting a tab
brings it to the front; a DOM snapshot can show updated state while a background
tab still has stale rendered content. Then call `browser_take_screenshot` with a
filename such as `.rpi/browser-output/lightbox.png`. In extension mode, a filename
may resolve against the workspace directory, even with `--output-dir` configured.

## Resources and live updates

`mcp_resource` covers the MCP resource surface (read-only by spec — writing goes
through a server's tools):

```json
{"configPath":".rpi/mcp.json","server":"docs","action":"list"}
{"configPath":".rpi/mcp.json","server":"docs","action":"read","uri":"file:///README.md"}
{"configPath":".rpi/mcp.json","server":"docs","action":"subscribe","uri":"file:///README.md"}
{"configPath":".rpi/mcp.json","server":"docs","action":"unsubscribe","uri":"file:///README.md"}
```

A subscribed server pushes `notifications/resources/updated`. The adapter reads
the resource and shows the new content to the model as a message at the next turn
boundary (`TurnEnd`) — never mid tool batch, so an assistant `tool_calls` message
stays adjacent to its `toolResult`s.

Updates are queued **per session scope**, not globally: only updates produced
under the session the host is currently serving are injected, and a session
switch drops the rest. At delivery time the adapter asks the host for its current execution context.
On legacy registrations where that action fails, it checks the SDK session
environment, then falls back to the last observed tool scope when the
environment value is absent. Closing a connection or unsubscribing a URI drops its queued updates
and prevents reads from that subscription lifetime from enqueueing late results.
Subscribing again starts a new lifetime, so an older read cannot reach it.
It also drops content already queued by the old lifetime. Repeating `subscribe`
for an active URI reuses the server registration; after reconnecting, that
registration is restored once before the call completes.
Only subscribed URIs trigger background reads.

Unsubscribing always stops local delivery. If the server rejects the unsubscribe,
the adapter closes that transport so a later subscribe can start cleanly. Other
active subscriptions are restored on the next connection.

If the host rejects an update message, the adapter retries at a later turn
boundary while the same session and subscription lifetime remain active. Newer
reads supersede older failed deliveries, including reads already delivered by
another boundary. Retries respect the 64-update queue limit and preserve newer
queued content when it is full.

A subscription is marked **before** its `subscribe` request goes out, so a server
that pushes the first update while the handshake is still in flight is not lost;
a failed subscribe rolls the mark back. Closing a connection cancels an in-flight
background read instead of waiting for its timeout, and joins the connection's
dispatcher thread. Closing or shutting down first drains in-flight operations,
then purges their subscriptions and queued updates. The stopped connection stays
registered until its dispatcher exits, so late work cannot reach a replacement.

This works for stdio servers today; HTTP/SSE push is not wired yet. Direct-URL
`subscribe` is excluded by the schema; a configured HTTP server is also rejected
at runtime. Subscribe registers notifications but does not perform an initial
read: call `read` explicitly if needed. The 64-update queue and superseding reads
are not a lossless event log. Updates may be dropped after session changes,
unsubscribe, close, configuration replacement, or shutdown. Close/shutdown clear
local subscription state; transient reconnects restore it as described above.
The `subscribed: true` result is registration success, not a delivery guarantee;
`unsubscribed: true` confirms local retirement, not remote acknowledgement. Finish
with `unsubscribe` or `mcp_list` `action: "close"` when updates are no longer needed.

## Connections, bounds and cancellation

Connections are isolated by host session ID and canonical config path/server name
(or HTTP URL). Library callers without host context use a library-scoped fallback.
Initialization occurs once per connection. Config changes replace the connection.
Explicit discovery refreshes the catalog. Model-facing calls use the current
connection's catalog for up to 30 seconds. The stdio reader and HTTP SSE
responses invalidate it when they receive a `notifications/tools/list_changed`
notification. Replaced and closed connections discard their catalogs.
`mcp_list` with `action: "close"` releases an individual connection. Session shutdown
stops and joins the registration’s workers and drains its connections. Hosts
with plugin lifecycle callbacks stop admission at the begin callback and
complete cleanup before releasing the registration at finish.

The ABI executes on a background worker; `poll` is nonblocking. Cancellation and
per-request deadlines cover stdin writes, stdout reads, connection lock waits and
HTTP exchanges. The configured `timeout` defaults to 60 seconds; `timeoutSeconds`
overrides it for a call/list operation (1-300 seconds). A shared 15-second
initialization budget can be adjusted with `startupTimeout` in the server config. Timed-out/cancelled stdio connections are stopped,
including their process tree and owned pipe workers. HTTP cancellations send a
best-effort cancellation notification. Failed transports are discarded and the
next invocation reinitializes; tool calls are never automatically replayed.

Reinitializing the same server restores its resource subscriptions before the
next operation. Transport failures or cancellation during restoration leave them
available for the next invocation to retry. If the server rejects restoration,
the adapter reports the error and clears the subscriptions; subscribe again to
resume updates. Changing server configuration also clears the old subscriptions
and queued updates instead of transferring them to the replacement server.

Requests/responses are limited to 16 MiB. Discovery is limited to 100 pages and
16384 tools, with repeated pagination cursors rejected. The connection registry is
limited to 64 entries; close unused entries to free capacity. The last 8 KiB of
server stderr is attached to stdio transport errors.

Streamable HTTP supports JSON and incremental SSE responses, initialized
notifications, negotiated protocol/session headers, session expiration and DELETE
cleanup. JSON-RPC responses are matched by ID. Server ping requests are answered;
other client requests return method-not-supported. Supported negotiated versions
are 2024-11-05, 2025-03-26 and 2025-06-18. Legacy HTTP+SSE endpoints (`/sse`) are
outside this adapter's scope; use a Streamable HTTP MCP endpoint (`/mcp`).

MCP `isError` results become host tool errors. Successful text and image blocks
cross the ABI as native host content. Other MCP blocks receive a text representation;
the original result, including structured content, is retained in result details.

## Scope and validation

The stable dispatcher avoids runtime tool registration. Prompts, sampling,
elicitation, OAuth, and automatic dynamic tool registration are not implemented;
resources are supported through `mcp_resource`, but resource updates over
HTTP/SSE push are not wired yet. `exposure` is parsed for configuration
compatibility; the stable dispatcher does not implement Pi's dynamic exposure
modes.

The guidance/schema regression tests consume the same metadata helper and JSON
files as tool registration, checking field descriptions/defaults, target
exclusivity, action requirements, and compatibility with host metadata:

```sh
cargo test --locked -p rpi-mcp-adapter registered_schemas
```

The registration integration test exercises compact discovery, argument checks,
denial before spawn, and probe isolation through the plugin callbacks. It also
checks that separate registrations using the same session ID have independent
connections, event delivery and cleanup. [Registration fixtures](tests/registration_isolation.rs)
· [Resource delivery fixtures](tests/resource_delivery.rs)
For runtime changes, run `cargo test -p rpi-mcp-adapter` and
`cargo clippy -p rpi-mcp-adapter --all-targets -- -D warnings`.
Tests exercise persistent processes, pagination, blocked writes, cancellation,
size limits, stderr diagnostics, HTTP JSON/SSE lifecycle, session headers,
expiration, ping replies and native images. The separate package smoke harness
also tests the built DLL through the real host ABI:

```powershell
$env:RPI_MCP_DLL = 'C:\path\to\rpi_mcp_adapter.dll'
$env:RPI_FAKE_MCP_SERVER = 'C:\path\to\fake_mcp_server.exe'
cargo test --manifest-path tools/rpi-package-smoke/Cargo.toml mcp_dll -- --ignored
```


The fixture-based native smoke test uses an isolated agent home and loopback
provider. Use a native build that supports project authorization and tool
result retention, plus the built adapter and `fake_mcp_server`:

```sh
python3 packages/rpi-mcp-adapter/tests/mcp_native_smoke.py /path/to/rpi /path/to/adapter /path/to/fake_mcp_server
```
