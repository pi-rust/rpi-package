# rpi-optchat

[简体中文](README.zh-CN.md)

OptChat's persistent chat memory for the `rpi` Rust agent.

A native port of the memory model in
[jonaslsaa/pi-optchat](https://github.com/jonaslsaa/pi-optchat) (MIT): the whole
conversation is kept in an append-only log, folded into a bounded summary view,
and read back with `zoom` and `search`. In Pi, OptChat *is* the chat — it sends
the view in place of the transcript. A plugin cannot rewrite a request, so this
port keeps OptChat's memory and exposes it to the host instead:

- the current session branch's messages and tool activity are logged as
  `optchat-entry` custom entries through the `AppendEntry` runtime action;
- the log is folded into a summary tree whose view stays inside a 128 KB budget;
- summary lines can be rewritten by a model (`/optchat compact on`), stored as
  `optchat-node` entries and falling back to extractive cuts when unavailable;
- the view shape (its parts and merge batch) is stored as `optchat-view`, so a
  resumed session shows the same lines instead of re-folding the log;
- memory mirrors into a per-profile project store (`.rpi/optchat/<profile>.jsonl`)
  so another session can attach it, and Claude Code / ChatGPT / JSONL / text
  history can be imported;
- the model reads it with the `zoom` and `search` tools;
- the user reads it with `/optchat view`, `/optchat zoom` and `/optchat search`;
  internal entries use the entry-renderer response `{"display":false}` so a
  supporting TUI does not duplicate the ordinary transcript;
- `register_before_agent_start` appends one short pointer line to the system
  prompt so the model knows the memory exists.

Storage is the session branch itself: memory follows a fork, disappears with a
discarded branch, and reloads with a resumed session. The summary lines and the
cross-session profile live beside it; there is no background worker, no
durable-scheduler state, and no model call unless compaction is switched on.

## Install

```sh
rpi install rpi-optchat
```

For a checkout, use `rpi install --path packages/rpi-optchat --force` or
`rpi dev --package rpi-optchat --no-watch`.

Requires an `rpi` host whose `GetSessionBranch` runtime action confirms
`filtered: true` and whose `AppendEntry` action accepts `{"customType","data"}`.
The plugin refuses to read a branch it cannot filter rather than treating the
whole branch as memory.

## Tools

| tool | purpose |
| --- | --- |
| `zoom` | `id`, optional `n`, `offset`, `limit`. `n = 1` opens message `id` whole from the log, paged at 25000 characters. A larger power of two opens the summary block of `n` messages starting at `id` (id must be a multiple of n) into its two halves. |
| `search` | `text`, optional `before`. Finds logged messages containing the text (case-insensitive), newest first, 20 per page; `before: id` continues with older matches. |

Both tools read the current session branch only; both return text plus
`details.kind = "optchat"`.

## Commands

```text
/optchat                 status: messages, view lines, bytes, kind counts
/optchat view [lines]    the summary view, newest lines first (default 40)
/optchat view all        the whole view, capped at 30000 bytes
/optchat zoom <id> [n]   open message id, or the block of n messages from id
/optchat search <text>   find logged messages by content
/optchat note <text>     append a durable note to memory
/optchat import <file> [--format claude|chatgpt|jsonl|text]
/optchat profile [name]  show or switch the cross-session profile
/optchat recall <text>   search the profile store, beyond the retained window
/optchat attach [name]   copy a profile store into this session
/optchat compact on|off  rewrite summary lines with a child model
/optchat fit             merge the view as far as the tree allows
/optchat help            the command list
```

`import` reads UTF-8 text up to 4 MiB, at most 2000 messages, and detects the
format from the file name and content (override it with `--format`):

| source | shape |
| --- | --- |
| Claude Code | `{"type":"user"\|"assistant","message":{…},"timestamp":…}` lines |
| ChatGPT | a `conversations.json` export, walked through its `mapping` and ordered by `create_time` |
| JSONL / Codex / OMP | any JSON document, or per-line objects carrying a role and text |
| text / markdown | one note per non-empty line; headings lose their `#` markers |

Relative import paths resolve from the session project. The command splits
arguments on whitespace, so use a path without spaces.

Each imported message keeps the day it was written and an origin, so the view
head reads `[IMP <day>] note` and a later reader can tell imported history from
this session's own turns. Nothing is resumed: an imported request is a record,
not a new one.

## What is captured

| event | entry kind | text |
| --- | --- | --- |
| `before_agent_start` (`prompt`) | `user` | the prompt that starts the run |
| `message_end` (`user`) | `user` | text blocks |
| `message_end` (`assistant`) | `talk` | text blocks |
| `tool_execution_start` | `tool` | `name(arguments)`, clipped to 2000 bytes, with the call id as `receipt` |
| `tool_execution_end` | `echo` | the result's text blocks, with the call id as `receipt` |
| `/optchat note`, `import` | `note` | as given, with an optional import origin |

`custom` messages and `toolResult` messages are skipped: the former belong to
other extensions, the latter duplicate the `echo` captured from tool
execution. The plugin's own `zoom`/`search` calls are not logged, because a
search echo of memory inside memory is noise. One message delivered twice within
10 seconds is logged once (a prompt arrives through both
`before_agent_start` and `message_end`).

Subagent processes (`RPI_ORCHESTRATOR_SUBAGENT`,
`LANGFUSE_PI_PARENT_TRACE_ID`) never write into the parent's memory.

## Summary lines: extractive by default, model-written on request

Upstream asks a model to compress every leaf and every merge into at most 512
bytes. A plugin has no model entrypoint, so `/optchat compact on` spawns an
ephemeral child — `rpi -p --no-session --no-extensions --no-tools` — with the
session's provider and model, and stores the answer as an `optchat-node` entry.
It is off unless asked for, because every line costs a call; a failed, slow, or
unavailable call leaves the extractive cut in place.

Without compaction the view uses the deterministic fallback upstream itself uses
when a compressor refuses: a leaf keeps the head of its message (`kind: text`),
and a merge keeps the head of both halves joined by `⋯`, cut at 512 bytes on a
character boundary. Each saved message keeps up to 100,000 UTF-8 bytes. Use `zoom(id, 1)` to page
through the saved text. The shorter view helps locate the relevant message.

The view grows one line per message and, once it passes 128 KB, merges its most
due sibling pairs down to 64 KB (`/optchat fit` merges as far as the tree
allows). The merge order is a pure function of the log, so it can always be
rebuilt; the shape is also saved as an `optchat-view` entry, which is what keeps
a `/optchat fit` or a model-written layout stable across a resume.

## Configuration

| Environment variable | Effect |
| --- | --- |
| `RPI_OPTCHAT_PROFILE` | Initial profile when a branch has no saved binding. Default `default`. |
| `RPI_OPTCHAT_STORE_DIR` | Profile store directory. Relative paths resolve from the session project. Default `.rpi/optchat`. |
| `RPI_OPTCHAT_COMPACT` | Launch default for model compaction. `auto`, `on`, `yes`, `1` and `true` enable it. A saved setting takes precedence. |
| `RPI_OPTCHAT_COMPACT_TIMEOUT` | Per-child timeout, 1–600 seconds. Default 60 seconds, also used for invalid values. |
| `RPI_OPTCHAT_RPI_BIN` | Optional path to the child executable used for compaction. |
| `RPI_OPTCHAT_DEBUG` | Set to `1` for capture and lifecycle diagnostics on stderr. |

## Known limitations

- **Profiles attach, they do not merge live.** Memory is mirrored into
  `.rpi/optchat/<profile>.jsonl` (`RPI_OPTCHAT_STORE_DIR` moves that directory,
  for a read-only checkout); `/optchat recall` searches it and
  `/optchat attach` copies it back in as imported notes. Reads and appends take
  a per-profile OS file lock so separate `rpi` processes sharing the store do
  not interleave JSONL lines. Upstream instead serves one profile store as the
  live log.
- **Compaction is opt-in and per session.** A line costs one child model call, so
  it stays off unless `/optchat compact on` or `RPI_OPTCHAT_COMPACT=auto`.
- **Imports are one-way and bounded.** A source-specific parser is only promised
  for Claude Code and ChatGPT; other exports are read by the tolerant JSON reader.
- **No background agents or UI panels.** rpi already provides child agents
  (`rpi-subagents`, `rpi-orchestrator`) and renders commands as messages; the
  footer count is published through `SetStatus`.
- **Silent internal entries need host support.** The entry renderer claims
  `optchat-entry`, `optchat-node`, `optchat-view`, `optchat-profile` and
  `optchat-config` with `rc == 0` and `{"display":false}`. A supporting TUI adds
  neither a duplicate row nor a spacer or raw-text fallback, including for
  previously saved entries; no data migration is needed. Older hosts that do
  not honor this response, or sessions without the plugin loaded, may still
  display raw entries such as `optchat-entry: ...`. This is a TUI display
  contract, not a storage/privacy rule or a new live-entry event. Memory still
  follows the session branch; `/optchat view`, `zoom`/`search`, and the footer
  remain available. RPC/print modes do not call entry renderers.
- **Tool activity depends on host event dispatch.** rpi 0.24.0 dispatches
  `tool_execution_start`/`tool_execution_end` to plugins during interactive and
  `--mode rpc` runs, but not in `--print` runs; user and reply capture still
  works there. The [host requirements](HOST-REQUIREMENTS.md) track the open request.
- **Branch switches are read from lifecycle events when the host sends them.**
  `SessionBeforeTree`/`SessionTree`/`SessionBeforeSwitch`/`SessionBeforeFork`
  drop the cache before the branch changes; on a host that does not dispatch them
  the plugin falls back to a `GetSessionBranch(limit: 1, newestFirst)` watermark,
  which costs one call per turn boundary.
- **Session and profile reads are bounded.** The session log retains up to
  20,000 messages. Older entries leave the view and `zoom` in batches and IDs
  are never reused. Profile appends keep growing the JSONL file. `recall` and
  `attach` refuse profile files over 64 MiB and read up to 5,000 deduplicated
  entries with the highest IDs. `recall` returns up to 20 matches from that
  window. See the [profile store](src/store.rs).
- **Capture is best effort.** A failed `AppendEntry` never fails the turn and the
  entry is not committed to the in-memory log, so a later capture can retry
  without creating a phantom message. `/optchat note` reports the persistence
  error. Set `RPI_OPTCHAT_DEBUG=1` to see automatic-capture failures on stderr.

## Verification

```sh
cargo test -p rpi-optchat            # unit tests + the host-facing suite
cargo clippy -p rpi-optchat --all-targets
```

`tests/host.rs` drives the plugin through its ABI with a fake host that answers
`GetSessionBranch`, `AppendEntry`, `SetStatus` and `GetExecutionContext` the way
`rpi` does, and covers what only shows up against a host: the `filtered: true`
refusal (an unfiltered branch is never read as memory), `afterSeq` paging,
reloading when another writer added a message, `SessionBeforeTree`/`SessionTree`
dropping the cache, persist-before-commit with a host that rejects the append, the
duplicate window, the footer being published and cleared, and the entry renderer
declining foreign types. The fake returns a non-zero rc when it rejects a write,
because that is the ABI; a `{"error":…}` body with `rc == 0` is a success.

The unit tests cover the log/tree/view invariants (bounded lines, collapsing,
tiling, paging with stable ids, UTF-8-safe clipping, search paging), the
compaction child (a stub executable that answers, fails, or times out), the
profile store (name safety, locked concurrent append/read, malformed lines), the importers
(Claude, ChatGPT mapping order, generic JSONL, text), the entry renderer
(explicit hiding of internal entries including legacy message data and null
metadata, foreign types declined) and the command/schema
surface. End-to-end checks against a running host are described in the pull
request: `/optchat note` writes `optchat-entry` entries, a second process
resuming the session hydrates them, the `search` tool executes through the ABI,
and a `before_agent_start` run shows the pointer line in the provider request.
Against a host that dispatches the session-tree events, `RPI_OPTCHAT_DEBUG=1`
prints `[optchat] SessionBeforeTree` / `[optchat] SessionTree` around an RPC
`navigate`, and the memory rehydrates on the branch the host selected.

## Attribution

The memory model, constants and tool/command vocabulary are ported from
`jonaslsaa/pi-optchat` (`src/core/memory.ts`, `src/core/tools.ts`), MIT licensed,
Copyright (c) 2026 Jonas Silva. This crate is an independent Rust implementation
against the `rpi-plugin-sdk` ABI; it shares no code with, and does not depend on,
the upstream package or the Pi runtime.
