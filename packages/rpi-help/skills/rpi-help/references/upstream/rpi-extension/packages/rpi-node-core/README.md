# rpi-node-core

[简体中文](README.zh-CN.md)

Transport-neutral Rust contracts for node identity, discovery, operations and
events. Node hosts, extensions and protocol adapters use these types to share
an identity and manifest across transports.

## Discovery contracts

| Type | Use |
| --- | --- |
| `NodeManifest` | Describes an extension's roles, protocol bindings and capabilities. Each capability names its source protocol. |
| `NodeReady` | Stdio bootstrap frame tagged `node_ready`. The host handles JSONL framing. |
| `NodeDiscoveryDocument` | Network document served at `/.well-known/rpi-node` by the HTTP adapter. A caller supplies the bindings advertised over the network. |
| `DiscoveryObservation` | Discovery provider result that can carry a locator, identity, manifest or raw `ExternalDescriptor` from a foreign protocol. |

`NodeReady` and `NodeDiscoveryDocument` validate the common protocol and
version and check that the outer bindings and capabilities match the embedded
manifest. Manifest validation rejects duplicate bindings and capabilities.
A node can advertise rpi-node, A2A, MCP and ACP together while keeping each
protocol's operation semantics. A discovery observation identifies a candidate
endpoint. The connecting adapter handles authentication and effective capability
negotiation. [Contract implementation](src/lib.rs)

## Owner identity and bounds

`node_id` identifies the node or workspace across starts. Each owner start gets
a fresh `owner_epoch`. `OperationRef` and `EventCursor` carry both fields. Use
`NodeIdentity::validate_operation` and `NodeIdentity::validate_cursor` when
accepting a reference from a client so stale owners are rejected after restart.
The validators cap encoded request, response and event payloads at 1 MiB and
external descriptors at 256 KiB. `rpi-node` applies `MAX_READY_BYTES` when it
encodes and decodes ready frames.

## Ownership and verification

`rpi-node` starts and shuts down the node extension and provides the protocol
adapter registry. Domain extensions implement their own operations and state.
`rpi-node-discovery` provides mDNS locators, and `rpi-httpcore` serves the
well-known document within its HTTP policy. [Node architecture](../../docs/architecture/node-core.md) · [Node host](../rpi-node/README.md) · [HTTP discovery router](../rpi-httpcore/src/node.rs)

Run `cargo test --locked -p rpi-node-core` from the workspace root. Unit tests
cover manifest consistency, discovery round trips, foreign descriptors,
payload limits and stale owner references. [Contract tests](src/lib.rs)
