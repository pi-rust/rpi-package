# rpi-office

[简体中文](README.zh-CN.md)

Read and edit open Excel, Word, and PowerPoint documents from rpi. The native
extension runs a loopback WebSocket bridge using wire protocol v3. The
pi-for-office task pane connects to the bridge and runs `office_*` operations
through Office.js. Install or sideload the add-in separately. [pi-for-office](https://github.com/dieuluucanh/pi-for-office)

## Connect a document

```sh
rpi install rpi-office
```

Restart rpi, then run `/office connect` in its interactive session. In the
Office task pane, open **Settings → Connections → Local Pi agent** and enter
that port. The bridge starts on demand and defaults to port `38617`.

```text
/office                   # Same as /office status
/office status            # Show state, port, and attached documents
/office connect [port]    # Start the bridge
/office close             # Stop the bridge and disconnect the add-in
/office restart [port]    # Stop and start, optionally on a different port
/office help              # List commands
/office-tools             # Show registered tools and their active state
```

Run `curl http://127.0.0.1:38617/health` to check the listener and see attached
panes. If the listener is up with no panes, check the add-in connection and port.
If another session owns the port, start this session's bridge on another port
and update the pane to match.

### Configuration

| Setting | CLI | Environment | Default |
| --- | --- | --- | --- |
| Port | `--office-bridge-port <port>` | `RPI_OFFICE_BRIDGE_PORT` | `38617` |
| Start automatically | `--office-bridge-autostart` | `RPI_OFFICE_BRIDGE_AUTOSTART` | Off |
| Extra `/health` origins | | `RPI_OFFICE_BRIDGE_ALLOWED_ORIGINS` | Upstream development and hosted add-in origins |

CLI values take precedence over environment values. Each environment setting
also accepts the upstream `PI_OFFICE_BRIDGE_*` spelling, with `RPI_*` taking
precedence. Extra origins may be comma- or whitespace-separated. Both
`SessionStart` and `AgentStart` can trigger the same one-time initialization.
This supports host modes that begin agent work without emitting `SessionStart`.

## Tools and document routing

The catalog registers 32 operations plus `office_list_documents`. The discovery
tool reports document IDs, names, Office apps, focus, and window count. The
bridge enables operation tools according to the capabilities of connected panes.
Older panes using the legacy capability path are limited to the v1 op set.
[Office tool catalog](catalog/office-catalog.json)

| App | Operations |
| --- | --- |
| Excel | `get_overview`, `read_range`, `write_cells`, `fill_formula`, `search_workbook`, `modify_structure`, `format_cells`, `conditional_format`, `charts`, `trace_dependencies`, `explain_formula`, `view_settings`, `comments`, `workbook_history`, `get_capabilities` |
| Word | `get_overview`, `get_capabilities`, `read_document`, `insert_text`, `replace_text`, `format_range`, `insert_blocks`, `insert_table`, `insert_page_break`, `insert_image`, `insert_hyperlink` |
| PowerPoint | `get_overview`, `read_slide`, `add_slide`, `add_text_box`, `format_slide`, `get_capabilities` |

Pass `document` with an ID, unique document name, or `"active"`. With no
explicit target, the bridge uses focus or an eligible single document. An
ambiguous call returns the candidate documents. The bridge consumes the selector
before passing the remaining arguments to the pane. For `office_excel_read_range`,
use arguments like these with a name from `office_list_documents`.

```json
{"document":"Book1.xlsx","range":"A1:B2"}
```

Hosts with the editor completion slot can complete `#` document mentions. A
unique name inserts `#<name>` and a duplicated name uses `#<id>`. The command
completion slot supplies `/office` subcommands. The bridge streams pane-initiated
assistant text and tool activity to the originating pane. On hosts that expose
the Abort action, the pane's Stop command aborts the associated run and clears
its pending reply.

## Bridge and host boundaries

- The listener binds `127.0.0.1` and accepts unauthenticated local WebSocket
  connections. The CORS allowlist applies to browser reads of `/health`.
- A pane can narrow its supported operations through `hello.ops`. Tool schemas
  come from the server catalog. The bridge accepts a result only from the pane
  connection that received its call.
- Calls time out after 120 seconds. Disconnecting the target pane fails its
  pending calls. Tool result text is clipped after 50,000 characters and
  oversized `details` is replaced when it exceeds 1,000,000 bytes.
- The workspace SDK currently pins `rpi-plugin-sdk` to `0.31.0`. Prompt guidance,
  completions, and reload cleanup use optional host slots. On a lifecycle-aware
  host each registration owns its bridge and worker. Session shutdown stops the
  bridge, and lifecycle finish joins the worker before releasing registration
  state. The crate uses SDK macros for ABI access.

## Verification

```sh
cargo test -p rpi-office
cargo clippy -p rpi-office --all-targets --no-deps -- -D warnings
cargo fmt --check -p rpi-office
```

- Loopback WebSocket tests cover the handshake, capability gating, tool results,
  focus routing, disconnect and cancellation, and `/health` CORS. [Bridge interoperability tests](tests/bridge_interop.rs)
- The fake host drives plugin registration, commands, pane prompts, tool
  polling, and streamed replies. The shared-registration test interleaves two
  registrations and checks isolation. [Registration tests](tests/registration.rs) · [End-to-end tests](tests/end_to_end.rs)

The protocol and catalog were ported from pi-for-office's MIT-licensed
`packages/protocol` and `packages/bridge-extension`. Catalog regeneration is
documented locally. [Attribution](THIRD_PARTY_NOTICES.md) · [Catalog maintenance](catalog/README.md)
