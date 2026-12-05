# Shared extension backend

`rpi-extcore` provides the shared runtime for the ACP and HTTP adapters. Each
adapter maps its protocol onto the core and communicates with the native host
using the existing RPC contract.

```mermaid
flowchart TD
    Browser[Browser] --> Web[rpi-web: frontend and entrypoint]
    Web --> Http[rpi-httpcore: HTTP and SSE]
    Plugin[rpi --http: native plugin entrypoint] --> Http
    Other[Other HTTP clients] --> Http
    Editors[ACP clients / Zed] --> ACP[rpi-acp: protocol mapping]
    Http --> Core[rpi-extcore]
    ACP --> Core
    Core --> Native[rpi --mode rpc]
```

## Ownership

- **rpi-extcore** owns native RPC children, request correlation, runs, cancellation, event projection/replay, transcript snapshots, native history traversal, question answer validation, workspace/project services, registry metadata and timings. It exposes ordinary Rust APIs and neutral outcomes, without Axum responses, ACP updates or plugin entrypoints.
- **rpi-httpcore** owns extraction/serialization, HTTP status mapping, cookie authentication, Host/Origin checks, SSE encoding and listener lifecycle. It can embed an existing core instance or run without a frontend. The separate **rpi-http** crate is only the native plugin entry point that maps the `rpi --http` flag and plugin lifecycle onto this library.
- **rpi-acp** owns ACP JSON-RPC, capabilities, content conversion, stopReason mapping, tool/diff/plan formatting, client request tasks and Zed/terminal-auth integration. Client request tasks belong here because they manage ACP transport resources; native run, text and answer semantics belong to the core.
- **rpi-web** owns Vite/React resources, `build.rs` embedding, frontend routes, Web configuration and native-extension/standalone entrypoints. The extracted core and HTTP code link into its existing extension library; users do not install additional extension libraries.

`rpi-stdio` supplies cancellable inherited stdout and byte-write timeouts to
stdio adapters. ACP and MCP own framing, queues, timeout policy and connection
cleanup. Native child lifetime and run settlement remain owned by extcore.
The Windows pipe calls are isolated inside the byte transport crate.

## Reusable MCP foundation

`rpi-mcp-adapter -> rpi-mcp-core` remains the reusable-library boundary;
`rpi-extcore -> rpi-mcp-core` also supports session-owned stdio and Streamable HTTP tools:

- **rpi-mcp-core** owns caller-instanced MCP connections, request context,
  subscriptions, delivery-batch lifetimes, transport bounds, cancellation and
  process-tree cleanup. It does not depend on the plugin SDK, ACP, HTTP server
  types or frontend code. MCP Streamable HTTP is an existing client transport,
  not an Axum/service adapter.
- **rpi-mcp-adapter** owns the existing plugin ABI/four tools, SDK context and
  session-environment interpretation, compatibility default runtime, host tool
  result projection, and custom TurnEnd messages. Core returns neutral resource
  updates and retryable batches, not host-role messages.
- Every core runtime owns its registry and queues. Sharing configuration files
  or using identical scope strings does not share connections across instances.
  Share an `Arc<McpRuntime>` deliberately when one service should own them.
- Core denies unsafe code except for its private audited OS process module,
  which owns Windows suspended/headless Job Object setup and Unix process groups.
  ABI-free does not mean all platform FFI is unsafe-free.

### MCP server adapter

`rpi-mcp-server` is the serving counterpart of the MCP client boundary above; it
is not part of `rpi-mcp-core` and must not add server policy there:

- **rpi-mcp-server** owns MCP JSON-RPC 2.0 framing (one frame per line), the
  `initialize`/`tools/list`/`tools/call` and
  `resources/list`/`read`/`subscribe` surface, progress, resource-update and
  cancellation mapping, `tools/call` concurrency, output serialization and the
  plugin flag plumbing (`--mcp`). It must not own native child lifecycle, run
  settlement, transcript or history semantics; resource reads forward a bounded
  native `get_messages`/`get_state` request and never start a run.
- Native session lifecycle, prompt acceptance, settlement, cancellation and
  process-tree cleanup remain `rpi-extcore`'s (`HostSession`,
  `begin_prompt`/`abort_run`, `RunTracker`). The adapter only maps them onto MCP
  requests and results.
- Two entry points share one implementation: the `rpi-mcp-bridge` executable
  (owns its own stdin/stdout, needs no host change) and the `rpi --mcp` plugin
  entry, which claims `{"ownsStdio":true}` exactly like `--acp` and `--http`.
- HTTP/WebSocket transports live in this adapter, not in `rpi-extcore`: Axum
  routing, session headers, access checks, SSE framing and the WebSocket bridge
  are wire concerns. All three transports drive the same transport-neutral
  dispatcher, so tool, resource and cancellation semantics cannot drift. The
  WebSocket endpoint (`GET /mcp/ws`) is a private extension, while MCP clients
  must use stdio or Streamable HTTP.
- In-process stdio has a single owner. `--mcp` is therefore mutually exclusive
  with `--acp`, `--http`, `--webserver`, `--web`, `--server` and `--webui`, and
  every one of those adapters rejects `--mcp` before claiming stdio. The
  standalone bridge sidesteps the conflict entirely and stays the recommended
  integration for MCP clients.
- stdout carries protocol frames only; diagnostics use stderr, because a stray
  stdout line corrupts the MCP session rather than merely adding noise.
- Bounds are adapter policy: a 16 MiB frame ceiling, at most 16 concurrent
  `tools/call` requests, 64 queued outbound frames and a 256 KiB tool-result text
  ceiling. Closing stdin drains already-dispatched calls for up to 600 s.
  A write idle for 30 s while input is open, or for 2 s after EOF, ends the
  connection. `SessionShutdown` or an I/O error aborts calls and output.
- The adapter maps answerable native `ui_dialog_request` events to
  `elicitation/create` for clients that advertise elicitation. Core validates
  the answer against the native dialog. Unsupported, declined or expired
  requests are denied and recorded in the tool result. Cancellation or native
  closure releases the pending client request. The native run tracker still
  determines when the call completes. MCP prompt templates and sampling are
  outside the supported surface.
- Resource updates are settlement-driven: the adapter subscribes to the native
  event stream and emits `notifications/resources/updated` for subscribed URIs
  when a run settles. It does not poll the transcript.
- Stream resumption is adapter state, not core state: retained SSE events live in
  the HTTP session (bounded per stream and per session) and a resumed POST replays
  them without re-executing the request. Expired events fail closed with `404`
  rather than silently dropping frames.

### Session-owned MCP tools integration

`rpi-extcore::external_tools::ToolServer::{Stdio, Http}` wraps `StdioToolServer`
and `HttpToolServer { name, url, headers }` without ACP types.
`HostSession::configure_tools(servers, cwd, scope)` is protocol-neutral;
`configure_stdio_tools` remains a compatibility wrapper.
Extcore owns one caller-instanced MCP runtime per configured native session,
discovery, atomic native catalog registration, request routing, deadlines,
cancellation and child cleanup. ACP strictly parses `mcpServers` on
`session/new`, `session/load` and `session/resume`, resolves relative command
paths against the explicit session cwd, checks native session identity and maps
the configuration into that API. It does not own a parallel tool engine.
`mcpCapabilities.http` is true and `sse` false: Streamable HTTP tools use POST
JSON or POST response-body SSE, not legacy SSE or background GET streams.
Core owns `ConfiguredHttp` / `discover_http` / `call_http` and the matching stdio
APIs, with frozen configuration and live-generation admission. ACP only maps
explicit `type: "http"`, `name`, absolute HTTP(S) `url` and required `headers`
array (`[]` allowed); stdio remains implicit. Headers support static
Authorization/custom values, are lowercased, and reject case-insensitive
duplicates, controls, reserved transport/framing and hop-by-hop names. URLs
reject userinfo, fragments, surrounding whitespace and controls; query strings
are opaque and potentially secret. See the
[core HTTP policy](../../packages/rpi-mcp-core/README.md#in-memory-streamable-http-targets-tools-only).
Typed HTTP disables ambient proxies and redirects; legacy MCP behavior remains
unchanged. This trusted-client outbound authority permits local/private HTTP,
not an SSRF sandbox; recommend HTTPS, particularly for credentials.

Nonempty configuration requires native commands `configure_external_tools` and
`external_tool_response`, and events `external_tool_request` and
`external_tool_request_closed`. Extcore checks these capabilities before spawning
MCP children or contacting HTTP endpoints. Empty configuration remains compatible with older hosts. Native
rpi owns model-visible tool registration, schema validation, tool-call provenance,
result validation/projection and persisted history. Extcore forwards raw MCP
results as `externalToolResult` (including text/image metadata, `isError` and
`structuredContent`) for native validation; unsupported content produces an
explicit error, never silent removal. ACP separately projects ordinary native
tool events/history into ACP updates; its presentation is not native result
projection and does not create another transcript.

Omission on a live session retains configuration; explicit identical configuration
is allowed, but changed configuration is rejected before history replay. A fresh
load/resume requires the client to reprovide configuration and credentials.
Commands, arguments, environment secrets, HTTP URLs/opaque queries and headers
are not persisted in transcripts, registry metadata or a parallel database.
Live equality includes cwd/scope and lowercased headers after validation;
identical config does not requery or revive failed admission. Session scope isolates runtime keys;
export names are deterministic 64-character `mcp_` plus 60 SHA-256 hex digits of
the length-delimited server/tool tuple, not secrets or ambient global identities.

ACP configuration is bounded to 16 servers / 256 KiB encoded configuration.
The session catalog is bounded to 128 tools / 256 KiB, discovery to 30 seconds,
calls to 45 seconds, active requests and the reliable reader queue to 64, and
native outcome frames to 1 MiB. Native request closure and cancellation suppress
queued late responses; overflow fails closed. Cancelled calls are never replayed
or automatically reconnected: the target requires explicit fresh discovery.
Transport/RPC failure or HTTP 404 likewise retires the admitted connection;
`call_http` never initializes, requeries tools or replays. `isError` remains a
valid MCP result. HTTP cancellation notification (200 ms) and session DELETE
(1 second) are best-effort per-connection request timeouts, not a global hard
shutdown deadline, guaranteed server cleanup or undo of remote tool side effects.
Shutdown/owner drop cancels the runtime, and a retained cleanup supervisor joins
workers and terminates child trees within the documented OS/I/O limitations.

This path requires a supporting native build, not merely a newer adapter. It
adds no MCP resources, prompts, sampling, OAuth, legacy SSE/GET streams, plugin
activation, remote attachment or shared multi-protocol service. Existing MCP
adapter APIs retain their separate transport/resource behavior. Native transcript
authority and the neutral core/adapter boundary are unchanged; this does not
change the native host or Web implementation.

### MCP verification boundary

The three-OS MCP workflow runs default tests/checks for MCP core, adapter,
extcore, ACP, HTTP and Web Rust packages, explicit core `configured_http_tests`,
and the feature-gated `rpi-extcore/tests/{mcp_stdio_bridge,mcp_http_bridge}.rs`
using `test-support`. The stdio fixture uses real MCP shell children; HTTP uses
loopback peers. Both use an in-memory native peer, not a real-native smoke test.
ACP parser/protocol and extcore host tests cover strict configuration, old-host
compatibility, identity/capability gates, atomic registration, cancellation,
result bounds and ownership. CI retains core/adapter packaging (with the local
core path patch); only strict MCP core Clippy is a passing gate, not a claim
that existing extcore/adapter strict baselines pass.

Real-native ACP-to-MCP validation is a separate Windows Python harness,
`packages/rpi-acp/tests/mcp_stdio_native.py --help`, with required binary/build
provenance inputs and isolated local fixtures, not real credentials. Its retained
`results.json`, provenance, wire logs, native JSONL and PID audit are execution
evidence; neither source coverage nor CI configuration alone establishes a
successful native smoke run.

The new `packages/rpi-acp/tests/mcp_http_native.py --help` Windows proof requires
explicit bridge/native paths, SHA hashes, build marker and native verification
provenance; it uses a new evidence directory under the stage6 diagnostics root.
It is deliberately excluded from fixture-only CI without those prerequisites.
Inspect the recorded results and complete source manifest; a passing Windows
run does not qualify an installed extension, Unix native execution, TLS or
remote resource reclamation.

Nonempty-MCP fresh restore preflight uses extcore's neutral, bounded native v4
header metadata (64 KiB, exact ID, no messages). ACP rejects differing existing
recorded/requested canonical workspaces before either child spawns; empty or
missing recorded directories retain native launch-cwd fallback. Configuration
is never silently rebased or persisted. No-MCP restores retain compatibility.
As with other filesystem reads, metadata/canonicalization/open are separate
operations, not a hostile concurrent-filesystem guarantee.

## Bounded session discovery

`rpi-extcore::session_catalog` is an independent, caller-instanced read-only
service over an explicitly supplied native-transcript root. It owns validation,
finite resumable filesystem scans, generation budgets, cancellation/worker
cleanup, opaque cursor admission and globally sorted frozen summary pages.
Native v4 headers remain authoritative; there is no new registry writer,
transcript store, native spawn, model call or Web catalog change.

ACP resolves its existing ACP store, supplies cwd/cursor/limit and maps neutral
summaries/errors to v1 `session/list`. It owns capability negotiation,
connection-scoped request IDs/tasks, cancellation notifications, transport-close
output policy and RFC3339 formatting. It omits titles and treats optional mtime
as observed filesystem metadata, not authoritative activity. Empty scan pages
with a continuation are not completion. Cursor lifetime is bounded to the
connection's retained generations; listing grants no new filesystem authority.
See [core bounds and filesystem limits](../../packages/rpi-extcore/README.md#read-only-session-discovery)
and [ACP wire semantics](../../packages/rpi-acp/README.md#discovering-saved-sessions).
No fork/title/archive/mode/remote/v2 capability is implied. Fixture tests and
three-platform CI do not substitute for provenance-gated Windows native smoke,
installed-extension qualification, Unix native execution or deployment.

## Preserved behavior

- Keep `--webserver`, `--web`, `--acp` and existing standalone entrypoints.
- Keep `.rpi/web.json`, existing discovery/precedence, environment compatibility and explicit assets overrides.
- Keep `/api/v1` and the existing HTTP/SSE wire formats, including authentication and legacy header/cookie names.
- Keep ACP v1 initialization, capability negotiation, history replay, permissions/questions, model configuration, error categories and Zed registration.
- Keep existing Web and ACP transcript/metadata locations. The native host owns transcripts; supplemental indexes and timings do not replace them.
- Use validated native ready frames in both adapters. Offline peers now advertise the same handshake as the real host.
- Create, ordinary reopen, fork and clone wait for lifecycle admission in the
  request future. Cancellation while queued releases the request and any
  reserved capacity. After admission, the service retains completion and
  cleanup across request cancellation.
- Service shutdown closes session admission before waiting for the lifecycle
  lock. Create, reopen, fork, clone and area attachment recheck admission with
  the registry write lock before publishing a newly prepared host. A refused
  candidate is stopped or detached, and native retains ownership of transcript
  files created during startup.
- Registry writes open the parent directory on Unix before staging metadata.
  The writer flushes its temporary file and publishes it by atomic rename.
  Rename releases ownership of the temporary pathname. On Unix, the writer
  then syncs the same directory handle.
- Optional automatic session naming is bound to the native host that accepted
  the prompt or settled the compaction. Host closure discards queued work and
  cancels active generation. Results are stored only while the original host
  is still current. On service shutdown, the service waits for active naming
  work to finish cleanup before returning. The native naming worker owns its
  child and piped I/O through completion, timeout and cancellation.
- Automatic naming keeps up to 16 jobs, including at most two active workers.
  Each live host can queue one job per session. A replacement may queue its
  own job while the previous host's job finishes cancellation.
  A queued prompt retains up to 2,000 characters and a truncation marker.
  When capacity is reached, the session keeps its existing or fallback title.
- The turn-end watcher remembers its live session's transcript location for
  compaction naming. It checks the native header of the opened file before
  reading the bounded tail and resolves the location again when validation fails.
  A user-assigned title bypasses the compaction probe.
- Naming resolves compaction context from the parent chain of the live native
  leaf. Without a verified compaction, a fork or clone uses up to four user
  previews from its branch when the bounded tail confirms native copied those
  entries.
- Settlement naming retains up to 4,000 summary characters and a truncation
  marker per job. It asks native for the last user request at the compaction
  entry. Native verifies that this entry remains on the selected branch, so a
  later user request cannot change the naming input.
  A live settlement watcher remembers its own last used compaction ID.
- Acceptance acknowledges a command; `agent_end` does not complete a run. `agent_settled` determines the outcome. Reconcile cumulative/final text snapshots before responding to clients.
- Prompt-based naming anchors use a successful native acknowledgement. A
  rejected prompt leaves the first naming opportunity available. A registry
  write failure after acceptance leaves the native command response intact.
  Explicit and generated titles for attached native Areas live in the current
  service registry in memory. The persisted registry contains standalone sessions.
- Subscribe before sending an operation whose events you need, or before
  taking a replay boundary. Core publishes the projected state, replay entry
  and live event in sequence order after acquiring both guards. Cancellation
  while waiting for either guard leaves the cursor unchanged. SSE reconnects
  capture shared references to entries newer than the requested cursor. Each
  event is materialized when polled, and closing the stream drops its unconsumed
  references. A gap remains an explicit resync condition. Once a transcript snapshot has
  read its native replies and replay boundary, assembly moves their owned
  message, history and event payloads into the response.
- A saved-session preview checks native support before starting the reader.
  On Unix it reuses the last successful check for the same absolute native
  binary and project until the executable changes. Script wrappers and
  binaries resolved through PATH still probe on each preview.
- The service observer persists the latest authoritative settlement timestamp
  from a dedicated coalescing watch. It reads the retained value when it starts
  and persists the final value before releasing its subscription at closure.
  Service shutdown flushes observations still awaiting a registry write and
  retries the latest observation per session retained after a write failure.
  Settlement and permanent-deletion registry writes run on a blocking worker
  that holds the registry write guard through the durable commit.
- Run timing requests wait for reader capacity before acquiring session
  lifecycle admission. The blocking read owns its slot through completion.
  Session lifecycle admission covers routing and revalidation around the scan.
  A changed session source invalidates the result and its cursor. Scans for
  different native transcript roots maintain independent cursors.
  Both include retired hosts that have left the live session map.
  The Local Host socket stays readable after its write half closes. Core
  correlates and publishes authoritative settlements received during this
  drain before publishing `host_closed`.
  The service owns the live session and native host.
- Preserve request-ID isolation, bounded queues, timeouts and cancellation
  cleanup.

## Live model/thinking observation

Extcore's `configuration::ConfigurationRuntime` owns one shared observer per
native host, typed bounded snapshots/revisions and lease-free serialized
setters/readback. It polls at 2-second intervals, skipping missed ticks. Refresh
and setter/readback share a 10-second total budget including gate wait; initial
read has 10 seconds after obtaining the attach-owner lock. Up to two
state/catalog/state consistency attempts detect ordinary changes, not atomicity
or ABA. Latest-state watch coalescing is not event history; poll errors retain
the last good snapshot and mutation failure is not rollback. Missing required
observation capabilities leaves the legacy adapter path; thinking choices are
optional, while bad advertised replies remain errors. See the
[core contract](../../packages/rpi-extcore/README.md#live-runtime-configuration).

ACP owns full-list `config_option_update` projection, initial-response ordering,
one forwarder per attached session and the setter/delivered-revision gate. Core
retains native thinking current even outside choices; ACP omits an
unrepresentable select instead of lying about current state. No boolean options,
session modes, Web configuration changes or parallel persistence are added.
Only live configuration delivery has an explicit 2-second write deadline; a
possibly partial frame must make the whole connection terminal before being
dropped. Other writes retain existing backpressure, with interrupted-frame
fail-closed protection. Close/delete terminate native resources, cancel/join the
poll worker and drain/stop the transport forwarder; a failed 2-second drain
closes the connection, not just that session. Shutdown joins the owned poll
worker, not caller-owned operation futures; cancellation is cooperative.

The existing three-OS workflow adds explicit core/ACP configuration and dispatcher
fixture filters, included-file rustfmt and AST-only native-harness validation.
Its all-target check includes the native fixture example; no native harness is
run in CI. The authored Windows harness and isolated test-only DLL use SDK
`SetThinkingLevel` action 8 plus native readback for an independent change.
Neither authored harnesses nor configured gates prove a native/CI pass or an
installed DLL upgrade. Fresh source/binary/build provenance and retained execution
results are required separately. Earlier local-validation records below do not
qualify this Stage 8 configuration slice.

## Deployment boundary

The dependency graph describes shared code. Separate `rpi --acp`, `rpi --webserver` and `rpi-httpcore` processes still own separate runtime instances. To share live sessions, clients must connect to one service instance. HTTP can embed a caller-owned `Arc<Service>`; sharing JSON files between independent processes is not a live-session transport. Use a single writer per registry.

`rpi-http` exposes the API-only service through the existing plugin ABI
(`rpi --http`) and the `rpi-http-service` executable. It maps `SessionStart`,
`SessionShutdown` and `StdioLifecycle` onto `rpi_httpcore::serve_headless_until`.
The plugin requires normal model configuration, like `--webserver`, and does not
claim `requiresAgent:false`. The service it starts owns its own live session
registry and native children; loading the plugin into an Agent session does not
make that Agent session live in the HTTP service, nor does it share runs, dialogs
or events with it.

Remote ACP-to-HTTP attachment and a combined multi-protocol daemon are subsequent deployment features. TCP and other extensions can adopt the core later without changing this dependency direction.

## Verification contract

- Existing ACP unit and native integration checks cover streaming repair, authoritative completion, cancellation, dialog closure/late replies, permission policy, error handling, saved-session branches and plugin lifecycle.
- Existing Web checks cover configuration, embedded/external frontend delivery, authentication, native sessions, startup addresses and restart persistence.
- Core tests retain the moved registry, project, file/Git, timing, request-isolation and cancellation checks.
- HTTP tests prove a Rust caller and an HTTP client mutate the same core instance, preserve error/status mapping, and expose no frontend routes in headless mode.
- The API-only native smoke test covers real-host commands, snapshots/SSE, authentication and durable metadata recovery without model calls.

## Local validation

Validated on 2026-10-24 on Windows x64 with the installed rpi 0.7.1 host:

- `cargo test --workspace --locked` passed, including the existing optional-feature defaults.
- The 138 tests for extcore, HTTP, ACP and Web passed after the review fixes.
- Clippy passed with `-D warnings` for all four affected packages and their targets.
- Native Web startup/configuration/authentication/project/session checks and API-only HTTP smoke checks passed without model calls.
- ACP streaming, restart, permission-policy, plugin lifecycle, native goal/tool continuation and registry-auth checks passed.
- All 13 Open WebUI/Pipe and native UI-adapter tests passed in an isolated Python environment.
- All 21 release-distribution tooling tests passed. No publication was performed.

Review follow-up on 2026-10-24:

- Resolve a relative HTTP config filename against the launch directory before resolving its JSON paths. CLI filesystem paths are anchored to the launch directory; bare executable names retain PATH lookup. Native smoke checks use a relative config filename and a different child working directory, and verify the actual transcript location.
- Normal exit, forced termination, shutdown timeout and owner drop share idempotent finalization: publish `host_closed` to raw and projected/replay subscribers, clear dialogs, fail pending commands, and persist interrupted tool timings. Serialized cleanup retains ownership of the worker when a shutdown caller is cancelled; termination finalization survives cancellation of its caller.
- Regression tests exercise both cancellation stages, stalled-host shutdown, interrupted timing persistence and repeated cleanup. The native HTTP smoke test also verifies that deleting a live session delivers its terminal SSE event.
- Rechecked ACP streaming/restart, native plugin/goal behavior, all 13 UI-adapter checks and Web configuration plus standalone/extension IPv4/IPv6 startup. The direct native termination probe now receives both close events.
- Linux target checks passed for all extcore/ACP targets. The broader Linux check could not compile the HTTP test dependency `ring` because this Windows environment lacks `x86_64-linux-gnu-gcc`; Linux runtime tests were not run here.
