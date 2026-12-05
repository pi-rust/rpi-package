# rpi-todo

[简体中文](README.zh-CN.md)

Pi-compatible session todo extension for the rpi Rust agent.

An interactive user can open the same branch state with `/todos`. Use `includeDone: true` when checking completed items alongside pending work.

The `todo` tool manages the current conversation's todo list. Task IDs are
**zero-based**: the first task added is `#0`. Always call `list` first and use
the exact returned `id` for `update` or `toggle`; the ID is stable and is not
necessarily the array position after tasks are removed or a session is
restored.

```text
todo: list | add | update | toggle | clear
```

Successful mutations append a `todo-state` custom entry before publishing the
new in-memory state or returning success. The append must acknowledge a nonempty
`entryId`; persistence does not depend on tool-completion events. Each successful
tool result still includes the full state in `details`. Listing, unchanged
updates, empty clears, and invalid inputs do not append entries.

Session restore queries `customTypes: ["todo-state"]`, `order: "newestFirst"`,
`limit: 1` and requires `filtered: true` with at most one valid todo entry; it
never reads a full transcript. Snapshots are self-contained, so every unblocked
tool or `/todos` command reads just the latest snapshot on the current branch.
This also covers hosts that send neither `SessionStart` on first use nor
`SessionTree` on navigation; cached state is never used to infer the branch.
A failed restore (including an unexpected response entry) blocks reads and
mutations until a successful explicit session reload (`SessionStart` or
`SessionTree`), even on first use. A rejected append leaves the previous state
and next ID unchanged, and that committed state remains listable. An
unreadable or missing append acknowledgement may mean the host already wrote the
snapshot: both reads and mutations return an explicit error until session reload,
rather than implicitly rereading or retrying from stale state. `/todos` reports
these errors as visible message results with an `error` field and `Error:` text,
not a nonzero callback status that would discard the detailed error in the host.

Tool-result-only sessions from earlier releases cannot be restored through this
custom-entry-only API. This matches Pi's extension model:

- session restore replays the current branch;
- forked sessions inherit the fork point and then diverge;
- tree navigation restores the selected branch's state;
- no external todo JSON file is used.

## Tool actions

Use `todo` for actionable work tracking, not a project backlog, orchestration
DAG, or design approval. Write tasks with concrete acceptance checks and mark
`completed` only after those checks pass. Use `plan_mode_start` /
`plan_mode_complete` for read-only design and review instead.

| Parameter | Runtime contract |
| --- | --- |
| `action` | Optional; defaults to `list`. One of `list`, `add`, `update`, `toggle`, `clear`. |
| `text` | Required for `add`; trimmed before storage and must not be blank. Ignored by other actions. |
| `id` | Required for `update` / `toggle`; unsigned 64-bit integer, using an ID returned by `list` / `add`. |
| `status` | Required for `update`: `pending`, `in_progress`, or `completed`. Ignored by other actions. |
| `includeDone` | Optional boolean, default `false`; affects only `list` text. Result details always include all tasks. |

The registered JSON Schema encodes conditional requirements without requiring
`action` for the default listing. Prefer `update` when the desired status is
known: `toggle` flips completion and clears `in_progress`. `clear` removes
**all** tasks, including completed tasks, and resets the next ID to zero.
List first, using `includeDone: true` if you need completed IDs; do not reuse
stale IDs across a clear or branch switch. Missing/blank add text returns an
error in result details; missing/invalid update or toggle parameters can fail
the tool call. The schema describes well-typed model input; runtime also has
legacy fallbacks (non-string action becomes `list`, non-boolean `includeDone`
becomes `false`) that should not be relied on.

```json
{"action":"add","text":"Run the tests"}
{"action":"list","includeDone":true}
{"action":"update","id":0,"status":"in_progress"}
{"action":"update","id":0,"status":"completed"}
{"action":"toggle","id":0}
{"action":"clear"}
```

The result details contain the complete state:

```json
{
  "todos": [
    {"id": 0, "text": "Run the tests", "done": false, "status": "pending"}
  ],
  "nextId": 1,
  "action": "add"
}
```

New sessions start at ID `0`. Existing session-branch snapshots keep their
original IDs when restored, so changing this convention does not silently
rewrite history. `/todos` shows the current session branch. The extension
intentionally does not provide project scope, tags, file migration, or an
external backlog: those are outside Pi's todo semantics.

The interactive RPI UI groups successful todo updates into one task list.
Pending tasks use `[ ]`, the active task uses `[•]`, and completed tasks use
`[✓]` with dimmed, struck-through text. Each mutation returns the whole list;
older session snapshots with only `done` remain supported. This presentation
requires the matching updated RPI host; other clients receive a plain checklist.

## Developer schema compatibility

Top-level `additionalProperties: true` tolerates host-injected `__rpi` metadata
of any shape and other extra fields. This reserved field is ignored by the tool
and is not exposed as a model schema property.

## Build

```text
cargo build --release -p rpi-todo
```

## Native regression test

With matching preview host and todo DLL artifacts:

```text
python packages/rpi-todo/tests/native_todo_smoke.py --rpi /path/to/rpi --extension /path/to/rpi_todo.dll
```

Use the platform's `.so`/`.dylib` path on Linux/macOS. The test uses an isolated
profile/session and a deterministic loopback model to execute the real tool,
then verifies snapshots, no-op reads, restart recovery, branch navigation, IDs,
statuses and clearing. It makes no external model calls and does not replace
installed plugins.

## Linux musl installation

The x86_64 musl prebuilt library requires a matching musl `rpi` host and the
dynamic musl and `libgcc_s` runtimes (`apk add libgcc` on Alpine). GNU and musl
extension libraries are not interchangeable. Release CI verifies the library
with a musl `dlopen`/`dlsym` loader before publishing its GitHub and CDN archives.
