# rpi-btw

[简体中文](README.zh-CN.md)

`/btw` opens a side chat with Markdown answers, its own scrollback and follow-up
input. Side questions run through the host and stay out of the main transcript.

## Installation and host support

```sh
rpi update
rpi install rpi-btw
```

Restart rpi after installation. The side-chat protocol was introduced in rpi
0.6.0. Use a host compatible with the plugin build and exposing SideQuestion
action 25 with `protocolVersion >= 2`. The command probes capabilities before
each host operation and uses the same owner binding for the probe and request.
`/btw help` works locally without the probe.

## Usage

```text
/btw
/btw What does the current design assume about session lifetime?
/btw status
/btw hide
/btw show
/btw cancel
/btw new Explain the cleanup order.
/btw clear
```

| Command or key | Effect |
| --- | --- |
| `/btw`, `/btw show` | Open or resume the side chat. An empty thread shows an input box. |
| `/btw <question>`, Enter in the side input | Start or follow up. Questions submitted during generation are queued. |
| `PageUp` / `PageDown`, `Ctrl+Home` / `Ctrl+End` | Scroll, jump to the top or jump to the latest answer. Incoming text preserves the scroll position while you read older content. |
| `/btw hide`, Esc | Hide the view while generation continues. |
| `/btw cancel`, Ctrl+C with side focus | Cancel side generation and the queue. Completed turns stay available. |
| `/btw new <question>` | Cancel and discard the current thread and start a new one. |
| `/btw clear` | Cancel and discard the thread, queue and view. |
| `/btw status` | Show the latest request state, queued count and full available answer. |

Reserved commands match exact lowercase names. `new` also accepts a question
separated by whitespace. In a wide fullscreen terminal the side pane opens on
the right. Clicking selects focus and the wheel scrolls the pane under the
pointer. In regular mode or below 100 columns, side chat takes the whole view.
A host without an interactive UI can still return status.

## Context and limits

The host uses the model, provider binding and thinking settings active at
submission, including for queued work. A new thread starts with a fixed excerpt
of up to 64 KiB of committed user and assistant text from the main conversation.
Follow-ups include the side thread's successful turns. Partial failed or
cancelled answers can appear in the view. Side requests have no tools, and
history lives in memory. Normal completion of the main task allows the side
chat to continue. Session switch or close and extension unload or reload clear
side state.

- A trimmed question can contain 1–20,000 UTF-8 bytes. The host's default request timeout is 120 seconds.
- A single answer can contain up to 256 KiB and 8,192 text deltas. Exceeding either limit fails the request.
- One thread runs serially with up to eight queued questions. It retains up to 16 completed turns and 1 MiB of question and answer text. When older turns are trimmed, the view indicates `recent history only`.
- The host retains up to 16 owners and eight running or settling workers. A cancelled worker occupies its slot until it exits.

## Verification

Run `cargo test -p rpi-btw` for command parsing, owner binding, protocol gating
and queued feedback. See the [entrypoint and tests](src/lib.rs). The companion
host's `btw_package` integration test accepts the absolute path to a built
plugin in `RPI_TEST_BTW_LIBRARY` and uses a local fixture provider.
