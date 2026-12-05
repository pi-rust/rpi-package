# rpi-codemode

[简体中文](README.zh-CN.md)

Native `codemode` executes a bounded JavaScript async function body against the
tools active in the calling invocation. QuickJS runs inside the extension and
uses the host's ToolProgram bridge for native tool calls.

## Compatibility and installation

This extension is published and distributed through the package catalog and
per-platform GitHub Release assets. After the matching native host is installed,
install the package.

```sh
rpi install rpi-codemode
```

For a local build or an unpublished checkout, use the source path.

```sh
cargo build --locked -p rpi-codemode --release
rpi install rpi-codemode --path packages/rpi-codemode --force
```

The companion native host must expose ToolProgram action **30**, protocol v1,
with all **six capabilities set to the integer 1**.
`resultEnvelope`, `hostAccounting`, `parentProgress`, `losslessValues`, and
`resultReferences` and `contentAttachments`. The bridge authenticates with
host-injected, per-invocation `runtimeHandle` and `runtimeKey`.
An older/missing/mismatched host fails before guest execution or list output.
There is **no direct-call, subprocess or legacy-parser fallback**.

This checkout uses the workspace `rpi-plugin-sdk = 0.31.0` and the SDK's
`RuntimeActionId::ToolProgram`. Earlier checkpoints used SDK 0.3.20. Registration
sets `x-rpi-execution-mode: sequential` and `x-rpi-result-envelope: 1`. The outer
program requires Sequential admission. Independent nested Parallel tools can
overlap.

Build with Rust, Cargo and a native C compiler. On Windows, use MSVC build tools.

```sh
cargo build --locked -p rpi-codemode --release
# Load the locally built artifact with the matching new host:
rpi --extension ./target/release/rpi_codemode.dll
# Linux: ./target/release/librpi_codemode.so
# macOS: ./target/release/librpi_codemode.dylib
```

Use the artifact path from your Cargo build. When selecting tools with `--tools`,
include `codemode` and the tools you want it to call, as in `--tools read,codemode`.

## Public API

```json
{"action":"list","offset":0,"limit":32}
```

Returns `{protocolVersion:1,capabilities:{resultEnvelope:1,hostAccounting:1,
parentProgress:1,losslessValues:1,resultReferences:1,contentAttachments:1},tools:[{name,description,
parameters}],nextOffset:number|null}` in the result summary's structured details.
Pass `nextOffset` as the next `offset` until it is `null`. The list covers the
effective invocation catalog and excludes self and ancestor tools. Catalogs
follow native batch boundaries and freeze for one execution. Added tool names
carry accounting metadata.

```json
{"code":"const r = await tools.read({path:'Cargo.toml'}); print(r.content.length); return r.details;","timeoutMs":30000}
```

| Parameter | Contract |
| --- | --- |
| action | execute (default) or list |
| code | Execute requires a nonblank strict-mode JavaScript async function body with `await` and `return` available. Maximum 65,536 UTF-8 bytes. |
| timeoutMs | Strict integer 1..120000, default 30000. Execute includes catalog discovery. The parser also validates this field on `list` when supplied. |
| offset | List offset 0..1024, default 0 |
| limit | List page size 1..128, default 32 |

The schema allows additional top-level fields for host metadata injection. Guest
configuration uses the documented parameters.

### Guest globals

- `await tools.<name>(args)` / `await tools.call(name,args)` require JSON object
  arguments. Use tools.call for punctuation or helper collisions
  **call/list/emit/result/release**. Ordinary native isError rejects with an Error
  carrying the finalized result or receipt at `error.result`. Lifecycle failures
  abort even if caught.
- Results retain native content (including images), details, terminate,
  addedToolNames and usage where supplied. Small results are mutable. Large
  receipts are read-only, as described below.
- `tools.list()` returns a fresh JSON copy of the bounded frozen catalog.
- `tools.emit(resultOrContentArray, indices?)` selects ordered inline or genuine
  large-receipt text/image content while returning another summary. Large receipt
  emission needs no JS payload read or native-payload FFI transport. Small ordinary
  values remain mutable inline. It is not a tool execution.
- `tools.result(nativeResultOrErrorResult)` selects exactly one native child
  result with authoritative `isError`. The helper returns `undefined`.
- `tools.release(nativeResult)` releases a large receipt. It is a native no-op
  for an authenticated small materialized result. It is not a host tool call.
- `print`, `console.log/info/warn/error` capture bounded logs. Non-string values
  serialize as JSON and can throw. Do not log whole large receipts.
- Helpers/globals are frozen/nonreplaceable and capture bridge dependencies.
  No direct filesystem, network, process, require, timers, module loader or
  ambient host context is installed. Allowed native tools retain their authority.

Independent starts can overlap before completion polling.

```js
const [a, b] = await Promise.all([
  tools.read({path: 'Cargo.toml'}),
  tools.read({path: 'packages/rpi-codemode/Cargo.toml'})
]);
return {a: a.content, b: b.content};
```

At most **eight starts** can be active. Group larger sets into batches of eight or fewer.
Do not parallelize conflicting mutations. Native arguments/schema validation,
before/after hooks, approvals, cwd and effective tools remain authoritative.

## Results and exact native selection

Ordinary inline Done envelopes have this shape:

```json
{"$rpiToolResult":1,"isError":false,"result":{"content":[{"type":"text","text":"JSON summary"}],"details":{"status":"completed","result":42,"error":null,"logs":[],"calls":[],"durationMs":1,"terminate":false,"isError":false},"terminate":false}}
```

Script, resource, timeout and cancellation failures use bounded Done error envelopes.
negotiation/binding/request/worker infrastructure failures may use ABI Err.
Summary statuses are completed/error/cancelled/timed_out/terminated. Call records
contain name, status, `isError` and duration.
The **1 MiB final envelope** bound includes framing. Oversized inline output
compacts to Done error, never truncates into success or loses termination.

### Small mutable results versus large read-only receipts

| Native serialized result | Guest and tools.result behavior |
| --- | --- |
| Nonterminal **≤1 MiB** | Materialized mutable guest object, native reference immediately released. Selection snapshots the current supported content and details, including guest changes. Deleted/undefined details normalize to native null. |
| **>1 MiB** | Frozen lazy receipt with private WeakMap provenance. First field inspection reads bounded chunks, parses the **whole receipt** and deep-freezes it in the same 32 MiB guest heap. Selection forwards the **original native result without materialization**, even after successful inspection. |
| Terminal child, either size | The host attaches the original native receipt and cancels and disposes other calls before JS can resume. |

```js
// Exact native output without a Code Mode summary:
return tools.result(await tools.read({path: 'tiny.png'}));
```

```js
// large_tool must exist in this invocation's catalog.
// Forward a large receipt without accessing content/details in JS:
return tools.result(await tools.call('large_tool', {}));
```

```js
// Exact native error, without synthetic error text:
try { await tools.call('some_tool', {}); }
catch (error) { return tools.result(error.result); }
```

A captured WeakMap authenticates native identity and isError, including caught
error.result. The native flag remains authoritative when guest code clones a result or sets
`isError` on a small result. Exact selection injects neither a
Code Mode summary into selected details nor synthetic error-text blocks.

Exactly one selection is allowed. Repeated/fabricated/conflicting selections,
invalid serialization, mixing tools.emit (even empty), or returning another
content object fails. Selection misuse is sticky even if caught. Later throw,
cancel, timeout, OOM, lifecycle failure or terminal child overrides/discards
prior selection. The host owns usage, names and termination.

### Inspection and release

```js
// Inspect and release each result so a long loop does not retain them all.
// Field access materializes the whole receipt, not only the requested field.
for (let i = 0; i < 20; i++) {
  const r = await tools.call('large_tool', {});
  try { print({blocks: r.content.length}); }
  finally { tools.release(r); }
}
return {released: 20};
```

Release invalidates large receipts, including cached reading/forwarding.
Releasing a selected or emitted/pinned receipt fails before native free. A genuine small result needs no
native release and the helper is a native no-op. Use `tools.call('release',args)`
for a native tool of that name. Release does not undo effects/accounting. Native
storage admission does not guarantee inspection fits the guest heap.

### Ordinary native content promotion

```js
return await tools.read({path: 'tiny.png'});
// Or, in a separate program:
const image = await tools.read({path: 'tiny.png'});
tools.emit(image); // also accepts image.content
return {processed: true};
```

A returned non-array object with its own content selects inline blocks. Returning
an array produces ordinary JSON. Use `tools.emit(array)` to select its blocks. Nested arbitrary JSON is
not searched for images, and intermediate images are not auto-forwarded.

Supported blocks are `{type:'text',text,textSignature?:string|null}` and
`{type:'image',mimeType,data}`. MIME is image/png, image/jpeg, image/gif or
image/webp. Data must be nonempty canonical padded standard base64 (no whitespace,
URL alphabet or data URI). The check validates encoding. Unsupported block fields or types fail explicitly.
Business details can contain ordinary JSON. Serialization/budget failures are sticky.

Inline generated/emitted/small exact content remains **128 blocks / 1 MiB**, with
a **separate 1 MiB final-envelope** bound. tools.emit([]) selects empty output.
Ordinary promotion retains the summary in details, replaces summary text with
blocks, and appends bounded error text on failure.
Promoted summary content becomes `{promoted:true,count:N}`, avoiding duplicate
image base64. Explicit raw copies elsewhere remain ordinary caller JSON.

Native attachment uses its own payload bounds and the native retention quotas.
Multiple large receipts and inline content can now be emitted in order.
Multiple **whole-result** selections and mixing tools.result with tools.emit
remain unsupported. Use tools.result for one authoritative native content/details/
error outcome, or `tools.emit` for ordered content composition.

## Ordered native content attachments

```js
// Tool names must exist in the effective invocation catalog.
const first = await tools.call('large_tool', {});
tools.emit([{type:'text',text:'before'}]);
tools.emit(first);             // all native blocks, without inspecting in JS
const second = await tools.call('another_large_tool', {});
tools.emit([{type:'text',text:'between'}]);
tools.emit(second, [2, 1, 0, 1]); // range must be valid; repeat is intentional
return {processed: 2};
```


`tools.emit(value, indices?)` accepts a genuine large WeakMap receipt without
reading content/details into JS or transporting its native payload through FFI.
Captured native operations measure the selected content, then retain ordered
metadata-only parts. Small ordinary values remain mutable and emit inline.
Multiple large receipts and generated inline blocks can interleave. Subset,
reorder, repeated indices and empty selection are valid. Repeated emission of
one receipt still accounts for **one executed direct child**.
There is no public/private ID-based authority forgery.

```json
{"$rpiToolResult":1,"isError":false,"result":{"details":{"status":"completed"},"terminate":false},"contentParts":[{"content":[{"type":"text","text":"before"}]},{"reference":{"version":1,"id":"host-owned-id"},"indices":[2,1,0,1]}]}
```

Here `result.details` contains only the bounded **engineSummary**.
With `contentParts`, `result.content` is forbidden and whole `resultReference`
is mutually exclusive. Inline parts allow only `content`; reference parts allow
only `reference` and optional `indices`, with exact reference keys `version:1`
and nonempty `id`. Omitted or null indices select all blocks. `[]` selects zero blocks.
The parser produces typed inline/reference parts and resolves them in order
through the captured **live ActionBridge before destroy in both drivers**.
Cancelled, expired, foreign, released or otherwise unverifiable bindings/IDs
fail closed. Native owner/range/cancellation checks run again at final resolution.

Content emission uses the program's status and summary details. Emitting a
caught native error's content can complete with outer `isError:false` and
retain native error accounting once. Use `tools.result` to select one native
content, details and error outcome in a program without emits.

### Indices and bounds

Both large-reference and inline guest paths validate raw indices **before
serialization**. Undefined or null selects all blocks. For an explicit
selection, supply an array of at most **128 nonnegative integer primitives**. Length and each index are read
once into a new frozen null-prototype snapshot. Captured intrinsics, property
definition and JSON primitive-number encoding avoid Array prototype setters.
Custom toJSON, NaN/Infinity, scalar or boxed objects cannot widen selection to
all. Native selection also validates range. Invalid directives latch failure,
even when JS catches the exception and block any subsequent tool starts.

Native attachment limits are **256 parts / 256 blocks** and **32 MiB final
serialized content array**, checking each block's serialized cost **before each
clone**, including duplicates. Final budgeting includes brackets and commas, which are excluded from the measurement. The extension is stricter: **128 selected
parts / blocks** and a combined **32 MiB array including 4096 reserved bytes**
for a final diagnostic block (reason bounded to **512 UTF-8 bytes**, including
worst-case JSON escaping in the reserve). Inline-generated output remains
**128 blocks / 1 MiB** and the final metadata envelope separately stays **1 MiB**.
Native payload is not an inline frame. The unchanged 16-reference / shared
64 MiB retention quota also applies.

### Failure, pins and handoff

Explicit emitted receipts are **pinned**: release attempts latch failure before
native free. Eligible explicit parts survive JS throw, OOM or deadline with
outer error and a compact **last** diagnostic, only while their owning native
binding remains live. Cancellation/expiry/unverifiable ownership cannot attach.
A terminal child overrides **all** emits and whole selection, releases unrelated
receipts, and attaches its original native outcome without resuming JS.

An ordinary host budget/action error is not necessarily owner expiry. After
cleanup, an uncertain binding can regain **attachment eligibility only** by
exact read-only `measure_result_content` requests with `indices:[]` for **every
distinct already-emitted receipt** (at most 16). Every reply must have exactly
matching resultId, contentBlocks:0, encodedBytes:0 and bounded frame shape/size.
All probes must pass. The program retains the sticky failure and original error.
This does **not** retry the failed operation, start tools, read payloads, replay
effects or grant new authority. Cancellation, whole-result selection, terminal
handoff and known retained-reference cleanup failure never use this recovery.
Native final decoding checks live ownership again.

## Host transport, ownership and bounds

The sixth native capability, contentAttachments:1, is additive, but required
by this extension (all six must be exact integer v1). It
always starts with `resultMode:'reference'`. Native clients omitting that option
retain their original inline path. Reference poll manifests contain
version/id/byteLength/contentBlocks/isError/terminate. read_result uses strict
UTF-8 **byte offsets**, integer limits **4..65536**, stable EOF and ≤1 MiB response
frames. Only the owner can call `release_result`. Request disposal is independent
of reference release.
See the [host contract](../../docs/codemode-host-contract.md) for wire shapes.

The opted-in final attachment is metadata only:
`{$rpiToolResult:1,isError,resultReference:{version:1,id}}`, mutually exclusive
with inline result. Both native drivers resolve through their captured **live
owning invocation before plugin destroy**, preserving native text/images/details/
isError/terminate without payload transfer through JS/FFI. Stale/foreign/released/
cancelled/mismatched refs fail closed. Legacy non-opted native Done/Err is unchanged.

Attachment removes usage/added names, then the host merges finalized direct-child
usage/names/termination **once after descendant drain**, including ignored/disposed
or thrown outcomes. The extension never sums/re-emits child accounting. After
hooks retain authority over child results.
Terminal child output forwards original native content without resuming JS.
Small structured terminal errors have test coverage. A legacy `StepErr` cannot
carry `terminate`, so large legacy terminal errors remain outside that coverage.

| Resource | Bound |
| --- | --- |
| Guest QuickJS charged allocations | 32 MiB, including conservative allocation overhead |
| Guest stack | 256 KiB |
| Code | 64 KiB UTF-8 |
| Arguments / host response frame / generated returned JSON / final envelope | 1 MiB each |
| Native retained references | 16/program, shared 64 MiB invocation-tree storage quota |
| Advertised receipt JSON | 32 MiB engine guard. The native retention charge constrains actual size further. |
| Catalog | 1024 entries and 1 MiB. Page size 1..128. Native catalog limit 4096. |
| Logs | 256 entries / 64 KiB text total |
| Starts | 128 per tree, eight active, 16 retained requests per program |
| Error text | 4096 UTF-8 bytes in summary, 512 UTF-8 bytes for the appended content diagnostic reason |
| Selected native content | Engine 128 parts/blocks, 32 MiB array including 4096-byte diagnostic reserve. Native 256 parts/blocks, 32 MiB array |

The native retention charge uses the following formula.

`2*serialized_bytes + 4096 + 128*details_nodes + 256*content_blocks`.
Native cloning and serialization may precede quota checks. Rust JSON and bridge
buffers live outside the 32 MiB guest heap. The guest heap budget counts live
rounded allocations and overhead. Allocation failure latches outside JS and
ends the program even if the script catches the exception.

**RegExp is unsupported**, including literals, the constructor, dynamically compiled
regex and implicit `String.match`, `search` and `matchAll` regex creation. The
pinned backtracking engine cannot be interrupted, so Code Mode omits both
the compiler and runtime intrinsics. Plain string replace/split remain available.

Deadlines are cooperative. QuickJS interrupts ordinary loops. A bounded
Promise-job pump checks cancellation and deadlines and surfaces job
exceptions. Other native builtins may finish before interrupting. Getters/toJSON
remain subject to budgets. Pending promises with no runnable jobs or host calls
fail. Finalized native `isError` is catchable. Bridge, lifecycle and allocation
failures end the program. Await outcomes that matter. Unawaited work is
cancelled and may never finalize.

Each invocation owns fresh JS state and a worker. ABI execute starts it, poll is
nonblocking, cancel signals, destroy cancels/joins. On every exit pending calls
are cancelled and disposed. Completed requests dispose before guest delivery,
independently of retained receipts. The plugin releases unselected and unemitted references. Valid selections,
eligible emitted parts and terminal receipts hand off to the host. Native finish cancels/drains/clears refs.
Permits stay held while native workers settle. Delayed cleanup can defer DLL
unload. A failed or uncertain host operation ends without automatic retry or
replay. Cleanup depends on a responsive host.

## Security and remaining scope

The guest has language-level resource limits. Allowed shell, file and network
tools retain their host permissions and effects. Review partial effects before
an explicit retry. Cancellation, release and disposal leave completed effects in place.

Business JSON preserves legitimate runtimeKey/runtimeHandle/__rpi/__rpiRuntimeKey
names. ABI top-level injected __rpi stays host-owned. Both drivers' public-output
guard sanitizes actual injected metadata/credential values across callbacks,
Pending, legacy Done, opted-in successes/structured errors and plain errors,
including aliases/serialized JSON/collisions. It does not blanket-strip ordinary
names or bare numbers, nor defend against malicious plugin encoding/direct I/O.

The plugin emits bounded parent lifecycle updates and intent and finish audit
markers. Native transcripts and child history belong to the host. Companion
host and adapter work is tracked in the [current child adapter and Web checkpoint](../../docs/codemode-full-parity-matrix.md#current-child-adapter-and-web-increment).
See the [parity contract](../../docs/codemode-parity-contract.md) for remaining
acceptance criteria.

## Development checks and qualification

```sh
cargo fmt -p rpi-codemode -- --check
cargo test --locked -p rpi-codemode
cargo clippy --locked -p rpi-codemode --all-targets -- -D warnings
```

The manifest pins rquickjs 0.8.1. The engine transfers a captured `Ctx` reference
when handling a failed Promise job to match the pinned wrapper's ownership
behavior. The tests cover Promise-species exceptions, cancellation, heap and
stack bounds, capability negotiation, final envelope size, receipt ownership,
and native attachments. See the [ABI tests](src/tests.rs) and
[engine tests](src/engine/tests.rs).

Historical Windows and package qualification, including artifact hashes, failed
attempts and evidence limits, lives in the [qualification matrix](../../docs/codemode-full-parity-matrix.md).

The verification matrix records the historical result-codec and child-journal
checkpoints, artifact provenance, and the limits of each validation run.
[Code Mode verification matrix](../../docs/codemode-full-parity-matrix.md)
