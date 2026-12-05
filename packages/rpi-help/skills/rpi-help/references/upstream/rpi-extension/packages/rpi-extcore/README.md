# rpi-extcore

[简体中文](README.zh-CN.md)

Rust library for native-agent sessions, runs, transcripts and workspace services.
The Web and ACP adapters use its native RPC driver and neutral service API.
The native host owns the transcripts, and each adapter selects its storage paths.

## Start here

- Add the [Cargo dependency](#use-as-a-cratesio-dependency) and create a
  [`Service` with `BackendConfig`](#reuse) for your backend. Set `project`,
  `rpi_bin`, `registry` and optionally `session_dir` for your deployment. Share
  that instance with adapters and await `Service::shutdown()` on exit.
- To render a live transcript, call `service::snapshot_with_options`. The
  message limit defaults to 80 and is clamped to 1–400. Set
  `SnapshotOptions::include_history` to `Some(false)` to defer the diagnostic
  history request. Apply the returned snapshot and its buffered events, then
  resume after `lastSeq` within the same `eventEpoch`. Fetch a new snapshot if
  the replay boundary is evicted or the host is replaced. See the
  [replay limits](#projected-event-replay-limits) and
  [architecture contract](../../docs/architecture/extension-core.md).
- For saved sessions, see [read-only discovery](#read-only-session-discovery),
  [active-branch replay](#bounded-active-branch-replay-preparation) and
  [archival and deletion](#session-archival-and-permanent-deletion).

## Native startup failure and cleanup ownership

The ready handshake distinguishes EOF before ready, timeout, oversized frames,
invalid JSON and an incompatible protocol. Startup failures include the owned
child PID, observed exit status when available, and at most the last 16 KiB of
raw native stderr (decoded lossily with control characters filtered). Stderr is
continuously drained by a cancellable async reader and still forwarded to the
service stderr after ready; diagnostic-sink writes stay off async executors.
Windows uses a private, local-only overlapped named pipe, rather than Tokio's
blocking-backed conversion of a standard child pipe, so pending reads can also
be cancelled there without retaining the blocking pool.
After confirmed child exit the reader has at most 200 ms to drain final bytes,
then closes its pipe even if a daemonized descendant still holds stderr open.
Startup-failure reporting likewise bounds its drain wait and cancels the reader
on expiry. Reader retirement is not OS-exit evidence and cannot release the
independent launch lock. Never put credentials in native diagnostics. Existing
adapter error codes and successful ready frames are unchanged.

The 200 ms budget bounds diagnostic **pipe reading**, not arbitrary kernel I/O.
Forwarding retains the existing synchronous service-stderr sink on bounded-chunk
blocking writes. A stalled output destination can still hold a write and delay
runtime shutdown; do not advertise a universal shutdown deadline. These writes
must remain joined by runtime/plugin teardown: detaching them merely to return
from shutdown could leave code executing after its plugin library is unloaded.

Before launching, core acquires a supplemental OS lock named
`native-owner-<sha256(session-id)>.lock` in the supplied timings directory. The
blocking child-tree reaper owns that lock through actual child exit, not just
RPC EOF, request cancellation, a stop acknowledgement or a cleanup waiter
returning. If exit cannot be confirmed, cleanup stays owned and same-ID launches
in that directory fail closed. Confirmed cleanup releases the lock before it
signals completion. The reaper explicitly unlocks the file so a concurrent
Unix fork holding a descriptor copy cannot prolong launch exclusion. Stable
lock files are never unlinked; their existence alone
is not evidence of an active owner.

This is launch/cleanup exclusion for callers using the same timings directory
and requested session ID, not a replacement for the native transcript writer
lease or a global Service/Registry singleton. Different registries, native CLI
writers and aliases still rely on native's authoritative transcript lease.
Separate Service instances do not share live hosts or registry transactions;
applications must continue to use one Service per registry. There is no automatic
startup retry, lock stealing, transcript repair or prompt replay in this path.

Unix regressions use isolated shell children (not the installed native binary)
to cover bounded diagnostics, duplicate launch rejection, concurrent reopen and
caller cancellation. Fault-injected exit observations additionally verify that
a cleanup timeout or unknown exit cannot release launch ownership. Portable
async-reader tests exercise EOF, cancellation, continued diagnostics and confirmed
exit without pipe EOF. Unix daemon fixtures (requiring `python3`) additionally
hold inherited stderr outside the native process group to verify bounded runtime
retirement after normal shutdown, startup failure and startup cancellation; they
are not real native acceptance tests. Windows additionally uses a trusted batch
fixture through `HostSession` and `ProcessTree` to verify inherited named-pipe
writes reach startup-failure diagnostics, failed launches permit retry, and ready
children reject duplicates but can shut down and reopen.

## Transport-neutral native resources

`resources::ResourceSelection`, `Service::apply_resources`,
`resource_configuration` / `resource_operation` / `resource_operations`,
`manage_resources`, `release_idle_resources` and `resource_project_fence` expose
exact native selection, bounded persistent operation identities and owned idle
coordination without changing Web/ACP contracts. Capability negotiation uses a
bounded advertised pure native profile; unsupported backends fail closed.

With local resource management v1, extcore uses advertised per-kind commands
and shared recovery when available. It also supports the legacy `rpi resource`
entry point and uses it for a single all-kind catalog with one inventory budget.

`Service::resource_saved_history` is a nonexecuting, bounded canonical native
reader for closed/blocked sessions, including pending history. It never opens an
executable host, loads configured resources, repairs a transcript, or falls back
to another selection. Offline apply requires its fresh native idle proof. Explicit `supersedes_operation_id` preserves old terminal identities
and is allowed only after fresh original-binding noncommit proof; committed or
uncertain intents must recover with the original ID/payload instead.

See [native resource ownership and limits](../../docs/architecture/native-resources.md)
for project/external-owner scope, settings-capture limits, request/response budgets,
recovery semantics, and native-owned current/historical fork and clone initialization.
Configured destinations start at revision 1 without source retry authority; source
history and binding remain untouched. Cancelling a queued fork or clone
releases its reserved capacity. After lifecycle admission, the service owns
bounded completion across caller cancellation. Configured live sources are fenced for
current settings capture through destination completion; storage-uncertain sources
refuse before native launch. Exact destination metadata/configuration publish in
one Registry transaction only after verification, settings restoration. Ordinary reopen consumes owned-stop settings at that same final
publication boundary, never on pure resource readback. Failure retains the capture;
uncertain persistence latches the owner. Legacy resource-less forks keep their
existing behavior. Identical apply retries reuse only the latest replaceable
failure diagnostic's reserved headroom, without relaxing ledger/result limits.

`tests/resource_recovery.rs` compiles a local std-only mock native with `rustc`
and exercises these public Service/Registry failure and cancellation boundaries,
including bare-filename directory-sync persistence on Unix. It uses no credentials
or model service and is not real-native acceptance evidence.

The opt-in integration tests require an
explicit absolute trusted native executable and fixture library, never PATH.
These APIs do not grant installed-reference or project authorization to callers.

## Use as a crates.io dependency

`rpi-extcore` is published as an ordinary Rust library. Depend on the `0.2`
minor line so compatible patch releases can be selected automatically:

```toml
[dependencies]
rpi-extcore = "0.2"
```

The crate requires Rust 1.88 or newer. It does not start a server by itself;
applications create one [`service::Service`] per backend and pass its `Arc` to
protocol adapters. The `test-support` feature is intended for adapter fixtures
and is not required by normal consumers:

```toml
[dev-dependencies]
rpi-extcore = { version = "0.2", features = ["test-support"] }
```

The public API is protocol-neutral, but it still expects a compatible native
`rpi --mode rpc` executable at runtime. The crate does not bundle that binary,
manage credentials, or provide an HTTP/ACP transport.

`history::saved_session_metadata` validates the authoritative native v4 header
and exact ID using a 64 KiB first-line limit without reading messages or
persisting a sidecar. ACP uses this neutral metadata for nonempty-MCP fresh
load/resume preflight: existing recorded and requested workspaces must resolve
to the same directory, otherwise reject before spawning. Empty/missing recorded
directories retain native fallback; no-MCP compatibility remains unchanged.
This metadata snapshot is not a concurrent-filesystem sandbox.

## Session archival and permanent deletion

Session listing captures the matching registry metadata and live host references
together, then reads each live summary after releasing the service locks.
Project, tag, archived and pinned filters run before reading host state. The
live summary uses status, title, settlement, timestamp and sequence fields.

`service::session_metadata(archived: true)` closes only a provably idle native
host and waits for its actual exit before publishing archived metadata. History
is retained. Archived sessions reject open/fork/commands until an explicit
`archived: false` restore; restoring alone does not start a native process.
Busy sessions are not interrupted (`session_busy`); missing or unsupported idle
proof fails closed (`session_idle_unknown`). Metadata is validated before close.
Monotonic activity belongs to a registered live host. Retirement removes that
host's activity record after native exit.

`service::delete_session` closes an idle host, then discovers a unique native v4
history using bounded header-only reads. It acquires the native-compatible stable
`.lock` before capturing fingerprints and persisting a deletion manifest. The
same lock remains held through removal. Only that primary, its known temporary
and progress companions, and that UUID's supplemental timing files are removed;
project files, external attachments, fork histories and the stable lock stay.
Registry/preferences/resource records are forgotten only after cleanup succeeds.
A new deletion with no matching primary fails with `deletion_history_missing`,
even for a legacy registry-only entry: absence in the current configured root
cannot prove native never used another root. Repair the storage configuration
rather than treating this as successful permanent deletion.

Partially completed deletion retains its original persisted manifest and exposes
`deleting: true`. Reopen/fork/commands/resource apply are blocked with
`session_deleting`; explicit DELETE retries use the same fingerprints, including
after restart, and accept captured files already removed. Changed files are never
silently adopted. No automatic background deletion is started on registry load.
Single-session metadata, bulk metadata and deletion share a limit of 16
retained workers, including workers waiting for the lifecycle lock. When the
limit is reached, the request returns `session_retirement_capacity` before
making changes. Admitted workers retain ownership through caller cancellation.
These checks protect ordinary ownership and filesystem races, not a hostile
concurrent-filesystem sandbox. Native transcripts remain native-owned; core only
validates and removes precisely authorized files for this explicit operation.

## Native identity, ordered prompts and client text I/O

These are source contracts requiring a supporting native binary, not a claim
that a published crate or installed host already provides them. Native remains
the owner of message identities, pixel admission, built-in tool execution and
transcripts; core provides neutral validation, correlation and lifecycle.

- `HostSession::supports_message_ids()` requires the exact native advertisement
  `ready.semantics.messageIds == "sessionEntryId-v1"`, never a version guess.
  Core projects optional native `messageId` onto assistant text/thinking deltas,
  including final-snapshot reconciliation, and rejects missing/invalid/changing
  identity under the advertised contract. IDs must be nonempty, control-free and
  at most 256 UTF-8 bytes. Validated native history exposes `entryId`; page and
  fallback readers preserve it without synthesizing identity. Old hosts retain
  ID-less live output. Tool-call IDs and compaction summaries are not message
  identities; adapters decide which content chunks expose the optional field.
- `prompt::{PromptBlock, PromptContent, PromptProfile}` and
  `HostSession::begin_prompt_content` carry ordered plain text/inline PNG/JPEG.
  Core checks canonical standard base64, MIME/signature and structural budgets;
  native owns actual pixel decode, orientation and model-input admission.
  Exact v1 `ready.promptContent` is required before writing an ordered prompt;
  old/incompatible profiles fail closed, never omit images or fall back to text.
  `begin_prompt(String)` remains the unchanged legacy path. Constructors check
  aggregate blocks; the writer separately checks the final correlated command,
  including JSON escaping, envelope and LF.
- The v1 ordered profile caps blocks at 64, images at 4, each image at 1 MiB
  decoded / 1,398,104 base64 bytes, all images at 2 MiB decoded, aggregate text
  at 32 KiB UTF-8 and the complete prompt frame at 3 MiB. Native allows at
  most 2000 pixels per side / 4,000,000 pixels and a 64 MiB best-effort decoder
  allocation budget, not a hard total heap limit. URI/path input and fetching,
  data URLs, APNG, JPEG-XT, orientation transforms and lossy text fallback are
  not provided by this API. Native inbound frames remain 4 MiB.
- `file_io::{FileIOCapabilities, FileIOHandler, FileIORequest, FileIOResponse,
  FileIOCancellation}` and `HostSession::configure_file_io` install one
  session-owned neutral text handler while idle under the run lease. The exact
  native `fileIO` profile and configure/response commands plus request/closed
  events are mandatory. Identical capabilities with the same handler `Arc` are
  idempotent; changing either requires close/reopen. A handler must not retain
  `HostSession`; transport correlation must be retired on future drop (RAII).
  There are no ACP, filesystem-source or MCP calls inside this service.

Read/write authority is independent: neither flag uses legacy local tools;
read-only delegates read and rejects write/edit; write-only delegates write,
keeps read local and rejects edit; both delegate read/write and edit's complete
read-modify-write. Native permission hooks still precede execution. Selected
client operations never fall back to host source I/O, including image-file
reads; shell/extensions and unselected local operations are not an OS sandbox.
Write/edit serialization is per router + lexical path, not CAS or rollback;
a lost acknowledgement can follow a committed write. No automatic retry/replay.

The service admits at most 64 pending requests, with a bounded reliable reader
queue, 256 KiB UTF-8 text and 768 KiB encoded JSON payload. Native waits up to
60 seconds; core handlers have a 50-second deadline from admission (queue wait
included), followed by separately bounded 5-second native response dispatch.
Adapter handlers may impose a shorter deadline (ACP: 45 seconds). Cancellation,
settlement, native request closure, disconnect and owner shutdown cancel/retire
owned work; malformed/overflow routing fails closed rather than losing a request
silently. These are layered cooperative budgets, not a hard global shutdown
bound or remote-write undo guarantee.

Normal `cargo test --locked -p rpi-extcore -p rpi-acp` includes the new identity,
ordered-prompt, file-I/O and replay fixtures. The provenance-gated Windows
[`message_image_fs_native.py`](../rpi-acp/tests/message_image_fs_native.py) is
separate authored proof infrastructure; see the
[ACP validation scope](../rpi-acp/README.md#three-capability-validation-scope).
No build, test execution, native pass or deployment is established by this text.

## Read-only session discovery

`session_catalog::SessionCatalog::new(root, CatalogLimits::default())` is a
protocol-neutral, caller-owned catalog; construction performs validation only.
`page(CatalogQuery { cwd, cursor, limit }, CatalogControl)` advances a bounded
scan or returns a frozen page. Call `shutdown().await` to cancel and drain owned
workers. An admitted page returns its worker-produced result only after that
specific blocking task has exited, including worker-produced errors; sequential
awaited pages therefore do not overlap their own retained worker tails. Other
concurrent requests still receive `Conflict` at capacity without waiting. The
originating page alone polls its retained handle; pruning/shutdown only observe
completion. Dropping a page, including during this exit wait, cancels its control
without releasing admission early; catalog drop cancels workers, which retain
their cleanup owner until exit. A cancelled shutdown can be retried. This exit
barrier is not a hard timeout or preemption of synchronous filesystem I/O, and
does not move the existing result commit/cancellation-check point.

Deterministic per-catalog post-result/post-unlock tail gates in
`src/session_catalog_completion_tests.rs` cover single/default worker limits,
independent worker completion, errors, cancellation, owner drop, shutdown retry
and Send futures. They are filesystem-worker fixtures, not native RPC execution
or installed-extension qualification.

The explicit root contains `UUID/encoded-cwd/timestamp_UUID.jsonl`. Discovery
validates canonical lowercase UUID, native v4 header identity, creation timestamp,
filename and encoded absolute recorded cwd. Discovery and saved-session header
reads reject repeated top-level keys. Only the first line (64 KiB including
newline) is parsed; reads can include up to 1,023 discarded body bytes of bounded
read-ahead, charged to actual-read budgets. There are no body/tail parses, native
processes, writes, registry overlays or credential configuration. Matching
malformed/duplicate candidates fail; unrelated entries still consume budget.
Subdirectory symlinks and Windows reparse points are rejected; the configured
root itself may canonicalize. Metadata/open checks are separate operations, not
a hostile concurrent-filesystem sandbox. A cwd filter is an existing absolute
directory, compared canonically, not through blanket Windows lowercasing.
Missing recorded directories remain discoverable without a filter.

Defaults cap each step at 256 entries / 4 MiB actual reads / cooperative 250 ms;
a generation at 10,000 entries / 64 MiB reads / 16 MiB summary accounting /
30 seconds cumulative active work. These generation budgets fail with
`LimitExceeded`, never truncated success; caller cancellation/deadline have
separate errors. Header scratch, cursor/vector overhead are additionally bounded
by entry/path limits, not an exact allocator/RSS measurement. At most two workers
and two generations are admitted, without an unbounded wait queue. Synchronous
kernel I/O cannot be hard-preempted.

Incomplete scans return **empty sessions with a continuation**. Completion
freezes summaries sorted by `created_at_ms` descending then UUID ascending;
pages allow 1..=100 rows. Cursors are opaque, process-local and bound to canonical
cwd and limit. Scan tokens are single-use (even the one finishing discovery);
frozen-page tokens are retryable. Idle expiry is checked on admission after
60 seconds, and a fresh generation may evict the oldest nonbusy generation.
Stale/foreign/changed-filter tokens fail explicitly. This is observed discovery,
not a transactional filesystem snapshot; a listed session may later fail to load.
`modified_at_ms` is observed filesystem mtime, not authoritative last activity;
no title is invented from message text.

## Live runtime configuration

`configuration::ConfigurationRuntime::try_attach(Arc<HostSession>)` shares one
observer per host and returns `None` when `get_state` or `get_available_models`
is not advertised. Advertised malformed replies are errors, not legacy fallback.
`get_available_thinking_levels` is optional; without it, thinking is absent.
The neutral snapshot contains model identity/catalog, optional native thinking
current/choices and a monotonic revision. It introduces no ACP types or persisted
configuration, and does not acquire the prompt/run lease.

Polling starts after 2 seconds, uses a 2-second interval and skips missed ticks.
Each refresh or setter-plus-readback has one 10-second total budget, including
waiting for the shared mutation/refresh gate. Initial reading also has a
10-second budget, but waiting for the attach-owner lock is outside that budget.
Reads bracket the catalog and optional thinking choices with `get_state`, with
at most two consistency attempts. This detects ordinary changes, not an atomic
native transaction or ABA. Watch delivery coalesces to the latest state, not an
audit log; equal snapshots do not increment revision. Poll errors retain the
last good snapshot. Setter failure/readback timeout is not rollback: native
state may already have changed.

Validation caps catalogs at 1024 models, thinking choices at 32 and individual
strings at 4096 UTF-8 bytes. Native thinking current may legitimately be outside
its choices; core retains it faithfully and adapters decide representability.
`shutdown().await` signals cancellation and joins the owned poll worker; a
cancelled shutdown can be retried. Caller-owned refresh/setter futures observe
cooperative cancellation, rather than being joined by shutdown. Host closure
stops observation; owner drop cancels/aborts as a non-async fallback, with weak
host ownership to avoid cycles.

Fixture coverage lives in `src/configuration_tests.rs`; run
`cargo test --locked -p rpi-extcore --lib configuration::tests`.
This is fixture coverage, not real-native execution or installed-host validation.

## On-demand context usage

`HostSession::context_usage()` returns an optional neutral `ContextUsage` from
native `get_state.context`; `context_usage::parse_context_usage` also accepts an
already-read native state. Required used/window integers are validated strictly;
missing context or a zero/unknown window means no data, not zero usage. A known
context requires a nonempty native session ID (maximum 4096 UTF-8 bytes).
Native estimated/trailing provenance is retained when present. Valid usage above
the window is not clamped. No model-catalog dependency, monetary units, cumulative
stats, transcript read, persistent store or adapter types are introduced.

Each host admits one usage read with an immediate try-lock, no waiting queue.
The existing correlated native command path has a 5-second total caller budget,
including native writer backpressure, and host-closure cancellation. Caller drop
releases admission and correlation; late responses cannot settle a new read.
No run lease or background worker is acquired. A host not advertising `get_state`
is unsupported without a request; malformed advertised replies are errors.

This is native's compaction-aware current-context **estimate**, not a tokenizer
or a sum of historic token counters. `estimated: false` can still include
estimated trailing messages. Native `get_state` internally reads the full branch
and supplemental records; the bounded caller wait is not a bounded native
algorithm or a hard interruption of its work. Adapters choose emission timing,
identity matching, presentation coalescing and wire error handling.

## Modules

| Module | Responsibility |
| --- | --- |
| `host` | Native child launch, ready validation, isolated requests, raw/projected subscriptions, runtime settings and shutdown |
| `run`, `message` | Prompt acceptance, authoritative settlement, cancellation and cumulative text/thinking reconciliation |
| `service` | Project/session operations, forks, clones, organization metadata, transcript snapshots, session lifecycle and OAuth refresh |
| `events` | Replay boundary, event ordering, duplicate suppression and explicit resync requirements |
| `history` | Native transcript validation and active-branch recovery without client formatting |
| `session_catalog` | Caller-owned bounded native-header discovery, continuation and frozen summary pages |
| `configuration` | Shared bounded model/thinking observation, revision watch and serialized setters/readback |
| `context_usage` | Typed native context estimate parsing and single-flight, lease-free on-demand reads |
| `dialogs` | Question deadlines and validated answers, including multiple choices and comments |
| `registry`, `projects`, `timing` | Session metadata, project catalog and tool timings |
| `workspace`, `process` | Scoped file/Git access and background native processes |
| `reply`, `protocol` | Neutral operation outcomes and the existing native command contract |

Project catalog saves flush an exclusive staging file in the destination
directory before replacing the catalog. A failed save cleans up its staging
file and leaves the previous catalog available.

## Session-owned MCP tools (stdio and Streamable HTTP)

`external_tools::ToolServer::{Stdio, Http}` contains `StdioToolServer` or
`HttpToolServer { name, url, headers }` (`headers` is a `BTreeMap<String, String>`).
`HostSession::configure_tools(servers, cwd, scope)` accepts this neutral API;
`configure_stdio_tools` remains a compatibility wrapper. No ACP types,
temporary configuration files or configuration persistence are introduced.
Configuration is intentionally not `Debug`.
The caller must provide an absolute working directory and a scope. Empty initial
configuration works with older native hosts; nonempty configuration requires
both native commands `configure_external_tools` / `external_tool_response` and
events `external_tool_request` / `external_tool_request_closed` before any MCP
child starts or HTTP endpoint is contacted. Identical explicit live configuration
(including cwd/scope, with HTTP header names lowercased after duplicate checks)
is accepted; changed live configuration requires closing and reopening the session.
ACP handles only its
wire validation/mapping: omitted live configuration retains the existing one,
while a fresh load/resume requires reproviding configuration and credentials.
Configuration secrets (arguments/environment, URLs/opaque queries and headers)
are not persisted in transcripts, registry metadata or another database.
The neutral API bounds configuration to 16 servers
and 256 KiB encoded configuration.

HTTP targets use `ConfiguredHttp`, `discover_http` and `call_http`; stdio uses
the corresponding typed APIs. Both freeze live-generation admission: calls do
not requery, reconnect or replay after transport/RPC failure, cancellation or
HTTP 404. A result with `isError` is still an MCP result. HTTP requires an
absolute HTTP(S) URL without userinfo, fragment or controls, supports static
Authorization/custom headers, rejects case-insensitive duplicates and reserved
transport/hop-by-hop headers, and disables ambient proxies and redirects.
See the [core HTTP contract](../rpi-mcp-core/README.md#in-memory-streamable-http-targets-tools-only)
for the full header policy. This is trusted-client outbound authority, including
local/private HTTP, not an SSRF sandbox; prefer HTTPS. Legacy MCP APIs are unchanged.

Configuration holds the run lease. Discovery has one 30-second total deadline,
then all definitions are installed by one atomic native configure command before
publishing the session-owned bridge. Native rejection leaves no candidate owner;
cancellation after sending registration fails the host closed because commit is
otherwise ambiguous. Discovery drop cancels its `Control` and retains the blocking
worker join before runtime shutdown. No raw MCP/native errors containing server
configuration are forwarded by this bridge.

Native names are `mcp_` plus the first 60 hexadecimal SHA-256 digits of a
length-delimited `(server name, tool name)` tuple. Original labels appear only
in bounded descriptions. Schemas must already have an object root with
`type: object`; they are not silently rewritten. Native schema restrictions still
apply. Registration is limited to 128 tools / 256 KiB, descriptions to 8 KiB,
active calls and the reliable reader queue to 64, calls to 45 seconds, and native
outcome frames to 1 MiB. Queue overflow fails the connection closed, not just its
broadcast subscribers. Raw text/image results, `isError`, `structuredContent`,
and unknown metadata are retained in raw `externalToolResult` for native
validation/projection; unsupported content blocks produce explicit errors rather
than disappearing. Native rpi owns tool/schema validation, call provenance,
result projection and persisted history. ACP separately formats native events
and replay; it is not the native result projector. Runtime scope is explicit and
per-session, independent of the deterministic 64-character exported tool name.
This tools-only path does not add resources, prompts, sampling, OAuth, legacy
SSE/GET streams, plugin activation, remote attachment or shared service deployment.
POST response-body SSE is supported; no native or Web implementation change is
implied.

`HostSession` owns the bridge; reader/runtime routing is weak. Native closures
synchronously cancel calls and guarded queued output. Abort cancels current calls
without disposing the configured runtime (a cancelled MCP target needs explicit
fresh discovery before it can be used again; calls never automatically reconnect
or replay). Finish, termination, shutdown and owner
drop cancel the bridge. A separately retained supervisor joins all bounded call
workers and shuts down the MCP runtime on a blocking cleanup worker; it never
retains the session or bridge, avoiding owner cycles. Output already committed
to an OS pipe cannot be recalled, and cleanup inherits the core/platform limits
of terminating child processes and joining blocking I/O. HTTP cancellation
notification (200 ms) and session DELETE (1 second) are best-effort per-connection
request timeouts, not a global shutdown deadline, guaranteed remote cleanup or
undo of an already executed tool.

## MCP validation

Default package tests cover host registration/routing and lifecycle semantics.
Run `cargo test --locked -p rpi-extcore --features test-support --test mcp_stdio_bridge`
for real MCP shell-child cancellation, timeout, result and owner-drop fixtures.
Their native peer is in memory: these are not real-native smoke tests.
`cargo test --locked -p rpi-extcore --features test-support --test mcp_http_bridge`
adds loopback Streamable HTTP fixtures; default MCP core tests include
`configured_http_tests`. The three-OS CI runs these without a real-native binary.
The separate provenance-gated Windows Python harnesses are described in the
[ACP README](../rpi-acp/README.md#mcp-validation-and-native-smoke). Inspect their
retained diagnostic results for actual execution evidence. A source test or
configured CI step is not evidence that this native smoke passed; a successful
run qualifies only its recorded Windows source and binary hashes.

## Project image reads

`workspace::image(&Project, &str)` and
`service::project_image(&Service, String, FileQuery)` return
`Result<workspace::ProjectImage, (ReplyKind, serde_json::Value)>`.
`ProjectImage { bytes: Vec<u8>, media_type: &'static str }` carries binary content
without a JSON or HTTP dependency. The service resolves the configured project
ID; the workspace reuses its existing project-relative path resolver, including
hidden-path and canonical symlink/junction containment checks.

Only regular files up to 20 MiB are accepted, with metadata checks before and
after opening and a limit-plus-one bounded read. PNG, JPEG (`jpg`/`jpeg`), GIF,
WebP and BMP extensions must match their raster signatures; SVG, HTML and
mismatched content are rejected. This is signature validation, not full image
decoding or sanitization. As with existing workspace reads, canonical resolution
and opening are separate operations: concurrently hostile local filesystem
mutation is not protected by a race-free descriptor-relative sandbox.

## Reuse

Create one `Arc<Service>` per backend instance and pass clones to protocol adapters. Rust clients can call the same operations directly:

```rust
use rpi_extcore::service::{self, BackendConfig, Service};

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error + Send + Sync>> {
    let core = Service::new(BackendConfig::default())?;
    let projects = service::list_projects(&core).await;
    assert!(projects["projects"].is_array());
    core.shutdown().await;
    Ok(())
}
```

`HostSession::spawn_options` supports explicitly configured executables, model/provider, permission policy, new sessions, exact saved files and forks. `begin_prompt` subscribes before sending, holds a run lease and returns a protocol-independent run tracker. Prompt acceptance is not completion; only authoritative settlement completes the run. Adapters map `RunOutcome` to their wire formats.

`begin_compaction(Option<String>)` requires the native `compact` command and
uses that same lease, subscription and cancellation path. Its `RunKind::Compact`
tracker waits for correlated acceptance then `agent_settled`, without requiring
compaction-specific intermediate events. It emits the optional terminal summary
once as a neutral text delta (or `Nothing to compact yet.` for a declined result
without a summary). Compacted/declined map to `Completed`, aborted to `Cancelled`,
and failed/unknown outcomes to errors. After a locally requested cancellation,
a failed settlement instead maps to `Cancelled` without a failure-summary delta
(native can report provider abortion as failed); acceptance and authoritative
settlement are still required. Prompt tracker behavior, run timeouts and shutdown
ownership are unchanged.

`HostSession::subscribe_raw` is an internal adapter feed, including native response frames. Request callers receive their original IDs; native request IDs are isolated internally. Slow live subscribers receive an explicit resync requirement rather than silently truncated success. ACP treats overflow of its prompt stream as a failed run and stops that backend, retaining its established behavior.

### Projected event replay limits

Each session retains a contiguous suffix of at most 512 projected events, with
an 8 MiB budget for retained event data. The budget accounts for text, keys,
and values, including cumulative messages added by projection. Actual heap
use also includes allocator and container overhead. An individual event that
exceeds the budget still reaches live subscribers and advances the sequence.
Older cursors that cross evicted events receive a resync signal. A snapshot
whose event window was evicted returns `snapshot_events_evicted` so the caller
can fetch a new snapshot. The budget applies to the replay cache. SSE
subscriptions share retained event payloads and materialize one event per
poll. A pending replay can hold references to evicted payloads until consumed
or disconnected.

### Compact native message updates

Native hosts may advertise `ready.semantics.messageUpdates` as `compact-deltas`;
absence means the older `snapshot` mode. Compact text/thinking/tool-call deltas
retain `eventType`, `contentIndex`, `delta` and the nested event, but omit the
top-level cumulative message and nested partial. Structural events and final
`message_end` remain authoritative. This changes the default native wire format;
upgrade adapters and clients before upgrading the host, or explicitly request
`--rpc-message-updates=snapshot` as a temporary migration fallback.

The raw feed remains unchanged. The projected/replay feed supplements compact
text/thinking deltas with a live message assembled from structural snapshots so
existing Web row projection continues to stream. Compact tool deltas may also
carry the provider's current cumulative `id`/`toolName`; the projection uses
those identities without guessing, and updates arguments when their raw JSON
stream parses completely. While JSON is incomplete, it retains the last native
argument snapshot rather than fabricating a value. Initial block content
is retained, snapshots are never appended twice, and final metadata comes from
the host. This downstream snapshot projection is not a guarantee of linear SSE
traffic or lossless event reconstruction; compact native RPC and adapter/UI
projection have different contracts.

Durable workflow state is owned by the native host. `rpi-extcore` does not
project, decode, or mutate durable journal entries.

## Native run elapsed query (read-only)

`service::run_timings(&Service, id: String, query: RunTimingsQuery) -> ServiceReply`
reads persisted native v4 JSONL, including appends from a live native session,
without starting a host, watcher, registry writer or sidecar. The request type
is available at both `service::RunTimingsQuery` and
`run_timing::RunTimingsQuery`. HTTP route/extraction remains adapter-owned.

Request JSON: `{ "entryIds": ["committed-message-id"], "cursor": null }`.
Unknown fields are rejected. `entryIds` defaults to an empty list and accepts
at most 400 unique nonempty IDs, each at most 256 UTF-8 bytes. An empty list
returns no timings but still advances indexing. `cursor` is optional and at
most 128 bytes. Session IDs must be UUIDs and already known to this service.

Success is a `run_timing::RunTimingsPage` serialized as:

```json
{
  "timings": [{
    "runId": "native-operation-start-id", "lane": "main",
    "finalEntryId": "actual-committed-message-id",
    "startedAt": 1234, "finishedAt": 7890, "elapsedMs": 6656,
    "outcome": "completed"
  }],
  "complete": true, "cursor": "opaque-generation-token",
  "scannedBytes": 1042, "totalBytes": 1042
}
```

Timestamps are native signed Unix milliseconds; elapsed is a checked,
nonnegative `u64` difference, never message timestamps or client wall time.
Only matching `operation_started.id` (`intent.kind = run`) and
`operation_finished.runId` in the same lane generate a timing. The footer binds
to the last actual committed displayable user/assistant/toolResult message
within that interval (nonempty text/thinking, images and tool calls count), never
reserved IDs or an unchanged source leaf. `image_url` requires a nested nonempty
string `image_url.url`, matching the frontend's object shape.
Missing/reversed boundaries, no-output operations, navigation/compaction and
suspended unfinished runs produce no fabricated footer. Absent lane is treated
as `main` for backward fixtures; explicit lane strings remain isolated. Native
fork-import entries encode `lane: null` and do not count toward an active run or
replace its last entry. Explicit null lanes are ignored on records too (native
operation records require a lane string).

Each call advances at most 4 MiB / 4096 complete records. The buffered reader
stays inside the byte limit and the captured file length. Lines up to 32 MiB
are assembled incrementally; an unfinished final line is not EOF-complete.
`scannedBytes` is the cumulative consumed file offset (including partial-line
bytes); `totalBytes` is that call's file-length snapshot. `complete` means all
complete records through that snapshot were scanned, **not** that a live run
settled or that future appends cannot occur. Continue/poll with the returned
cursor, even after `complete: true`; the entry selection may change freely.
Each reply includes all currently indexed matches for the current selection,
not only the newest scan's matches. No-cursor calls reuse a healthy cached index.
A generation cursor is returned even on complete pages.

The service keeps up to 32 cached scans, keyed by canonical transcript root
and session ID. Row and total requests share that scan and use distinct cursors
for their projections. Each scan holds up to 20,000 completed timing records
and 128 active lanes. Only timing/active-run metadata is retained after
record processing; a bounded incomplete-line scratch buffer may temporarily
contain JSON content up to the 32 MiB line bound. After each completed line,
scratch capacity above 64 KiB is released; partial lines remain intact across
continuations. No message/tool body is written to disk. Two blocking
worker permits are held inside worker closures through cancellation; one cache
mutex serializes scans. Session lifecycle admission covers routing and result
validation. File reads run outside that admission. Metadata capacity,
oversized lines and discovery caps return `LimitExceeded`, never silent eviction
of individual timing records or a fake complete result.

Resolution uses the known session's registered project. Attached Areas use
their native transcript directory. Standalone sessions use explicit
`BackendConfig.session_dir`, then native user `settings.json`'s `sessionDir`,
then `RPI_CODING_AGENT_SESSION_DIR`, then `<project>/.rpi/sessions`. Relative
roots are project-relative. User settings are read with a 1 MiB bound; settings
with comments/unsupported JSON return explicit `Unavailable` rather than risk
selecting the wrong file (configure `session_dir` to override). Flat files and
one subdirectory level are supported, with at most 10,000 directory entries per
initial discovery. Successful paths are cached for continuations; filename IDs
and bounded headers must match the exact UUID and native header version 4.
Canonical containment rejects transcript symlink escapes. Directory symlinks
are not traversed. No filesystem path is accepted from the query/session ID.

Error mapping: `InvalidInput` for invalid requests; `NotFound` for unknown
service sessions; `Unavailable` for missing/unsupported native storage or bad
headers/JSON; `AccessDenied` for scope escapes; `Conflict` for stale/evicted or
invalid cursors, duplicate transcripts, truncation or detected replacement,
and changes to the session's timing source during a read.
**On Conflict, clients must clear accumulated timings and cursor and retry
without a cursor.** A stale cursor is rejected without removing or promoting a
healthy cached generation in the LRU. Once a cursor matches (or is absent), scan
errors, including detected file changes, remove the affected scan rather than
return stale timings.
Identity, size, modification and a trailing 4 KiB checkpoint detect ordinary
replacement/truncation. Metadata is checked before and after scanning. With
no new bytes, the already-verified checkpoint is reused. This is not a
race-free local filesystem sandbox or a full-file integrity audit: hostile
concurrent rewrites outside the checkpoint are not guaranteed to be detected.
No deployment/restart is required or
performed by this API.

The scan cache also budgets 96 MiB of retained buffer and timing data across
all entries. When that budget is reached, the least recently used scans are
evicted as a unit. A cursor for an evicted scan returns `Conflict`.
The partial-record buffer grows in powers of two up to the 32 MiB line limit.

## Bounded active-branch replay preparation

Saved transcript location uses the shared core limits of 256 workspace
directories, 32,768 other entries and a cooperative two-second scan budget.
The search completes within those limits before accepting a unique match.
The owner-resolved locator and legacy identity lookup keep their existing
layout and header validation rules.

`history::page::{BranchAnchor, MessagePage, HistoryRead, HistorySpool}` provides
protocol-neutral replay preparation. `HistoryRead::begin(Arc<HostSession>)` owns
the existing prompt/run lease until the adapter drops it after replay. It
subscribes before capturing a consistent retained event sequence boundary.
`prepare(saved_path)` validates every page and rechecks both the native anchor
and event boundary before returning a disk-backed oldest-first page stack.
Any intervening event requires retry; it is not silently merged into history.

Hosts advertising `get_messages` receive at most **128 messages** per RPC;
each serialized page is limited to **8 MiB**. Required entry IDs are nonempty,
at most 1024 UTF-8 bytes and unique throughout traversal. Cursor echo,
exclusivity, full intermediate windows, first/last IDs, progress, total count
and leaf anchoring are validated. Size validation counts serialized bytes
without keeping another JSON buffer. Bad advertised replies never select fallback.
Preparation has a **30-second** budget beginning at `HistoryRead::begin`; each
RPC gets the lesser of **15 seconds** and the remaining preparation budget.
Deadline/cancellation checks also surround parsing and bounded synchronous
spool operations; blocking filesystem calls are not forcibly preempted.

The random `create_new` temporary spool uses Unix **0600** creation permissions
(and inherited temporary-directory ACLs on Windows). It holds at most **512 MiB**,
including eight-byte page trailers, and is closed/removed on error, cancellation
or owner drop. Only a page and entry-ID validation metadata are kept in memory
for native paging, not the full transcript or a growing spool-offset index.

Only hosts lacking the capability use the saved native transcript fallback.
The actual open file is read with limit-plus-one reads: **64 MiB per file** and
**8 MiB per JSONL line**, including line delimiters. This path reuses the native
branch validator, checks the file's session ID against the native state, and
checks that the native session ID and leaf stay stable while building the same
bounded spool. It moves active-branch messages out of the parsed entries and
releases each window after spooling. The fallback's parsed data is bounded by the
transcript file limit. These limits apply to history preparation. The native
transcript remains the sole persisted source of truth.

## Optional paginated message queries

Matching native ready frames advertise `get_message_summaries` and
`get_message_window`. Core exposes typed, validated user-only summary pages
(default 10, maximum 100) and read-only nearby message windows (default 48,
maximum 100). Cursors are exclusive native entry IDs; `leafId` pins the branch
snapshot. A removed snapshot leaf is a conflict. There is no full-transcript
fallback or second transcript store for unsupported hosts.

HTTP maps these services to authenticated `GET
/api/v1/sessions/{id}/message-summaries?role=user&limit=10&beforeId=...&leafId=...`
and `GET /api/v1/sessions/{id}/message-window?anchorId=...&limit=48&leafId=...`.
Window continuation uses exactly one of `anchorId`, `beforeId`, `afterId`.
Old native hosts return unsupported (HTTP 501); malformed queries return 400,
invalid host pages 502, and removed snapshot leaves 409. Existing `/api/v1`,
legacy `get_messages`, snapshot/SSE replay boundaries and native ownership are
unchanged. Installing/restarting matching runtime layers is a separate step.

## Bounded native Code Mode child inspection

`service::{child_summaries, child_phases, child_body}` and the named request,
page, descriptor and cursor types in `service::tool_program_queries` expose
read-only native child inspection on an **already live** host. They require the
exact `toolProgramChildren` v1 profile plus all three advertised native commands.
Missing/old/mismatched hosts return Unsupported without sending a new command,
opening an executable session, or scanning a generic transcript.

Begin pages return at most 32 authoritative summaries with `state: unknown`.
Phase pages return at most 32 matching phases and scan at most 128 candidates;
empty pages with continuation are valid. A complete data page is at most 128 KiB
(no oversized-first exception), not a 128 KiB bound on the compatibility RPC
frame's duplicated data/result. Bodies require exact native child/phase authority,
use at most eight chunks / 64 KiB decoded bytes per page, and verify each returned
chunk's SHA-256. Consumers must stream all pages to verify the aggregate body hash.

Core validates source/leaf/direction/target cursor binding, ordered identities,
descriptor shape, page and decoded budgets, canonical base64 and chunk checksums.
Malformed host replies and unclassified native rejection/storage failures are
sanitized HostUnavailable; request preflight failures remain InvalidInput. No
retry, execution, parent settlement, adapter database or synthetic assistant
message is introduced. `originVerification: forkCopy` preserves historical origin
IDs without claiming a destination run checkpoint; missing final/close stays
uncertain and scan exhaustion never means execution completed.

Native separately advertises bounded post-ACK child commit events and explicit
resync-on-lag. `service::tool_program_events::{supported, parse}` independently
negotiates that exact profile and validates typed begin/phase/resync metadata:
pinned source/lane, native IDs, flags, descriptors and strict nested fields.
The complete original event is at most 32 KiB and its data at most 16 KiB,
checked before cloning; unrelated events remain ignored even on older hosts.
Parsing trusts the negotiated native post-ACK promise, not an independent
checkpoint/body verification. Native transcripts remain authoritative.

### Child snapshot and replay handoff

`service::child_snapshot(&Service, id, ChildSnapshotQuery)` is a new explicit
read-only operation, separate from the unchanged ordinary transcript snapshot.
Example request:

```json
{"children":{"direction":"newestFirst","limit":8,"maxBytes":32768},"phaseLimit":2}
```

It requires both exact query and event profiles. Only a fresh newest-first window
is accepted; use the existing typed page APIs for historical continuations.
A snapshot reads at most eight begins and one bounded newest-first phase scan
(up to eight phases) per child, without a hidden pagination loop or body read.
The entire future has a 30-second budget, including existing native correlation
and writer backpressure; an existing per-RPC timeout can win that same deadline.
No worker, run lease, cache, transcript scan or execution is started.

Core subscribes before capturing the replay boundary, pins native query pages,
revalidates their branch and host identity, then captures the replay end and
selected metadata under the history lock. It does not first clone unrelated
message/tool bodies. The complete result and selected-event accounting are each
bounded to 128 KiB. Eviction, discontinuity or byte overflow returns Conflict
with `child_snapshot_resync_required`, not truncated success. Continue the
existing replay/subscription strictly after `lastSeq`; later eviction still
requires resync. Core replay sequences and native entry sequences are distinct.

Pinned `page`/`phases` and their cursors remain unchanged. `observations` fold
validated overlapping events by stable native identity; a bounded identity table
also rejects cross-child entry-ID/sequence contradictions. `events` carries typed
metadata and its applied/duplicate/outside-window/resync disposition. New children
outside the selected window and native lag signals set `resyncRequired`; clients
must refresh rather than treat that window as complete. Ordinary parent run
settlement is untouched.

A child outcome requires the actual final and adjacent closed records and their
native flags. Final alone is `finalObserved`; missing final/close or exhausted
scans cannot imply success. Outcomes describe observed child history (historical
in a fork), never destination execution, parent settlement, or unread body
availability/integrity. HTTP/ACP mappings and Web cards/reconnect/HMR remain
unfinished; this API does not automatically change their existing behavior.

Focused fixtures cover strict events, overlap, resubscription, sparse pages,
replay eviction, byte budgets, source conflicts, cancellation, same-ID host
replacement and the total deadline. The opt-in ignored
`actual_native_readonly_child_snapshots` test requires explicit absolute
`RPI_CODEMODE_NATIVE_BIN`, `RPI_CODEMODE_NATIVE_EVIDENCE`, a new
`RPI_CODEMODE_CORE_EVIDENCE_OUT`, and `RPI_CODEMODE_NATIVE_SHA256`. It compiles a
std-only fixed-discovery-exclusion launcher, forwards native pipes unchanged,
and opens only copied retained sessions. The launcher is not a protocol mock.
Current Windows evidence covers 26 real-native/core snapshots, 38 selected
children, zero execution events, exact final/closed facts and unchanged source
primaries. It does **not** qualify live native-core overlap or adapter/UI behavior.

Metadata ancestry/eager custom backends are not an RSS bound. See the
[latest qualification checkpoint](../../docs/codemode-full-parity-matrix.md#latest-neutral-child-snapshot-and-replay-integration)
for evidence, failed preliminary probes and remaining work. No installation,
production restart or deployment is performed.


### Ongoing bounded child subscription

`service::child_subscription(&Service, id: String, ChildSnapshotQuery)` returns
`ServiceResult<service::tool_program_live::ChildSubscription>`. The receiver is
created before invoking the existing bounded `child_snapshot`, with independent
query/event/branch-identity capability gates and the same host Arc checked at both boundaries.
The additive native `toolProgramBranch` profile must be exactly
`{"version":1,"command":"get_tool_program_branch","identity":"bindingAndLaneGeneration"}`,
with that command advertised. Older hosts retain existing read-only pages and
snapshots but cannot open this live feed; there is no optimistic legacy fallback.
`subscription.snapshot() -> &ChildSnapshot` is the immutable initial result;
`subscription.next().await -> Option<ChildStreamItem>` follows its `lastSeq`.
Pinned native pages, cursors, fork provenance and public initial observations
are never mutated. Working observations seed both query phases and validated
snapshot overlap/terminal facts, using the same identity, merge and outcome
rules as snapshots, not a second lifecycle implementation.

The exact Serde DTO (boxed Rust event/observation fields serialize transparently)
is:

```text
{"type":"update","seq":<core sequence>,"event":<validated ChildEvent>,
 "observation":<ChildObservation or null>,"disposition":"applied"|"duplicate"}
{"type":"resyncRequired","seq":<last consumed core sequence>,"reason":<reason>}
```

`event.seq` is a native entry sequence, not the outer core sequence. `observation`
is present for applied phase facts and null for duplicates; outcomes still need
actual final/adjacent closed records and do not settle the parent. The native
source session and main lane are strictly checked before returning any child
metadata. Unrelated events advance the core cursor without returning their
payloads. Queued events already included at or before initial `lastSeq` are
skipped. Lag is terminal even if dropped frames might have been snapshot overlap.

`ChildResyncReason` serializes as `snapshotUncertain`, `hostReplaced`,
`hostClosed`, `hostError`, `receiverClosed`, `lagged`, `coreSequenceGap`,
`invalidChildEvent`, `nativeResync`, `outsideWindow`, `identityConflict`,
`unknownOldIdentity`, `phaseDiscontinuity`, `branchChanged` or `branchUnavailable`.
Each emits one sanitized terminal
item, then `None`: no untrusted error payload is forwarded, no refresh is hidden,
and no completeness is inferred. A replacement host with the same session ID
cannot join the old feed; checks occur before and after receive. As with any
lock-free delivery boundary, later replacement cannot retract an already returned
item. Callers explicitly request a new subscription/snapshot after resync.
Before each child delivery (including duplicates), bounded fresh summary/phase
reads prove retained facts and the incoming frame against one pinned current
leaf. Native identity reads bracket attachment and every live proof: destination
session/main lane, UUIDv4 live binding ID and explicit lane-mutation generation
must still match attachment. Ordinary append may advance the final head without
changing generation. Navigation (including away/back to the same leaf), fork or
binding replacement cannot reuse that proof. Retained begin/phase equality,
incoming phase membership and the second bounded summary check remain required.
Inconclusive, evicted or conflicting facts terminate with explicit resync, not a
hidden scan or optimistic old-branch update. Each proof uses at most 12 RPCs:
two identity reads (2 KiB each), two summary heads and eight phase pages
(32 KiB each), without following continuations. Both attachment and each proof
have one 30-second budget. Dropping a pending `next()` preserves its frame.

Host-bound APIs use core-owned launch identity, not an invented `ready.sessionId`
field. A native `--fork` chooses its own destination ID: core finalizes that
owner's destination exactly once from the existing validated `get_state`
readback before publishing it. Unfinalized forks fail closed; ordinary owners
cannot be rebound. Live branch identity is an additional bounded native query,
not a replacement launch-owner identity, transcript store or authority token.

All ongoing state is caller-owned and finite: at most eight selected children,
eight working phases per child, 128 recent canonical identities and 128 recent
complete event envelopes, plus the unchanged initial snapshot (128 KiB maximum).
Old unknown/evicted native identities conservatively require resync instead of
being reaccepted; exact retained duplicates are idempotent and contradictory
cross-child IDs/sequences fail closed. A native phase-index gap requires resync;
native entry-sequence jumps alone are allowed because other journal entries can
interleave. These are bounded metadata structures, not a claim about native RSS.

Dropping the subscription only releases its receiver/references, never kills or
cancels the shared host. `next()` is cancellation safe even after receive while
checking host identity. There is no detached task, poll watcher, child or parent
execution, worker, persistent store, transcript fallback or body read. Fixtures
use actual `TestEvents.send_projected` publication, including over 128 ongoing
updates; fixtures alone do not qualify native execution. The separate Windows
ACP proof `packages/rpi-acp/tests/tool_program_live_native.py` uses a real Code
Mode DLL and real bash child with a file gate released only after subscription
ACK. Local evidence in `target/branch-live-native-5/` and final-source repeat
`target/branch-live-native-6/` each records three post-ACK normal updates
(update/final/closed), exact native entry reconciliation and exited
retained process handles. This qualifies that isolated Windows path only, not
all lifecycle/fork cases on real native, HTTP live delivery, UI/HMR, Unix,
external providers, installed extensions or full parity. No deployment is implied.

## Native delegated-child observation / 原生子 Agent 观察

The typed `service::delegations` API reads native-owned, parent-scoped volatile
child rosters and compact message/tool event pages and requests native-owned
cancellation. It requires the exact `ready.childAgents` v1 profile; older native
hosts return Unsupported rather than an empty roster. No method launches a host
or creates a replacement transcript store. Native plugin owner checks remain
unchanged, and children cannot be independently prompted/resumed.

`turns` is the native unsigned 32-bit observation counter, not a configured turn
budget. Unlimited children may report more than 32 turns; roster/event capacity
limits remain independent of the number of model turns.

The complete cursor is `(parentSessionId, epoch, childId, afterSeq)`. Pages are
bounded to 32 events / 128 KiB; native retains 256 events / 1 MiB per child and at
most 32 children. Process restart loses this volatile data. `resyncRequired` and
`observation_gap` must be visible to clients; a partial event tail does not prove
successful completion. A native cancellation acknowledgement does not prove OS
process cleanup completion. `DelegationSubscription` polls the existing native
owner using that cursor, without a detached background task; dropping it ends
polling. Host replacement/unavailability terminates the stream explicitly.

`service::delegations` 提供父会话范围内的原生子 Agent 列表、消息/工具事件分页和取消。
仅在原生宿主精确声明 v1 能力时启用，旧宿主明确返回不支持。数据归原生所有，不启动
额外宿主、不建立替代历史库，也不支持子会话独立续聊。游标包含父会话、epoch、子 ID
及序号；淘汰、超大事件和宿主替换均显式提示。记录有界且只保存在原生进程内，取消
响应仅代表接受取消信号。订阅释放后停止轮询。
