# rpi Node Core and protocol bindings

The `rpi-node` native plugin registers `rpi --node` through the shared rpi
plugin ABI. Its `NodeHost` library owns node identity, owner epochs, startup and
shutdown. A `NodeExtension` implementation owns its domain behavior.

```text
native rpi → rpi-node plugin (--node, stdio lifecycle)
                  → NodeHost (identity, lifecycle, adapter registry)
                      → rpi-node-core (node contracts)
                      → selected NodeExtension (domain behavior)
```

## Discovery is layered

There is no single universal network discovery protocol. The implementation
uses a common document and permits multiple providers:

| Layer | Mechanism | Purpose |
| --- | --- | --- |
| Known URL | RFC 8615 `/.well-known/rpi-node` | Retrieve authoritative metadata from an endpoint already known to the caller |
| Local child | JSONL `node_ready` | Tell a parent process that `rpi --node` is ready |
| LAN | mDNS/DNS-SD `_rpi-node._tcp` | Locate candidate endpoints on a trusted local network; implemented by `rpi-node` |
| Managed network | DNS-SRV or a registry | Locate nodes in an operator-managed environment |
| Foreign protocol | A2A Agent Card, MCP metadata, ACP handshake | Discover a binding that another open protocol understands |

The providers produce a normalized observation but do not grant access. A
client still authenticates and negotiates effective capabilities. Discovery
metadata never contains passwords, cookies, QR tickets, model credentials,
project listings or session content.

## Multiple protocol bindings

A node does not have one mandatory application protocol. Its manifest can carry
multiple bindings:

- `rpi-node` for common identity, lifecycle, operations and event semantics;
- Work's domain protocol for projects, sessions, files and Git;
- A2A for agent tasks and artifacts;
- MCP for tools/resources/prompts;
- ACP for agent sessions, commonly over stdio.

The common model keeps the protocol source on each capability. An A2A task is
not silently presented as an MCP tool call, and an MCP server is not silently
presented as a Work workspace. Adapters may expose a normalized operation only
when they can prove the mapping; unknown capabilities remain unknown.
`ExternalDescriptor` retains foreign descriptors for protocol-specific
consumers without making their schemas part of Node Core.

## Native `rpi --node` plugin integration

The plugin claims stdio for an active `--node` invocation. In discovery mode,
its `SessionStart` worker loads the stable `node_id` from a bounded regular
identity file, creates a fresh `owner_epoch`, starts the built-in
`NodeExtension` with `NodeHost::start` and writes `NodeHost::ready_line()` as
the first stdout frame.

In service mode, the worker hands the launcher's control token to a separately
installed executable over stdin. It emits `node_service` after that handoff and
forwards the executable's validated `node_ready` frame. The executable owns
the advertised node and its listeners. Stdin EOF or host shutdown closes the
active node or service. The plugin joins the worker before unload and reports
its exit through the host's stdio lifecycle action.

Domain implementations can call `NodeHost::start_with_adapters` to route
requests through the validated query/mutate/subscribe methods. When a node
exposes A2A, MCP, ACP or HTTP, those adapters share its extension instance and
owner epoch. An HTTP adapter that publishes mDNS discovery owns the listener,
its advertisement and their cleanup.

## Identity and lifecycle

`node_id` is stable for one node/workspace. `owner_epoch` changes on every owner
start. Operation references and event cursors include both, so a restart
cannot accidentally accept a stale operation or replay cursor.

Discovery is not identity proof: mDNS, a URL and a QR address can all be
spoofed or copied. Authentication, TLS/host checks and any protocol-specific
trust or signature rules remain separate adapters. The mDNS implementation
publishes only a locator, node identity/epoch and the well-known path; clients
must fetch and validate the full document before selecting a protocol binding.

## Boundaries

`rpi-node-core` has no Axum, ACP, frontend, plugin ABI or workspace type.
`rpi-node` has no HTTP implementation; it composes transport adapters.
`rpi-httpcore::node_discovery_router` is the thin RFC 8615 JSON adapter and
must be composed with the deployment's Host/Origin and authentication policy.
`rpi_routes_with_node_discovery` provides that composition for the existing
HTTP service router without moving node semantics into `rpi-extcore`.
HTTP and WebSocket serialization remain in the HTTP adapter boundary. A future
Work extension should depend on `rpi-node-core`, create one Work owner, and
never create a second owner for each transport.
