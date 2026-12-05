# rpi-node

[简体中文](README.zh-CN.md)

Native extension for `rpi --node` and Rust library for node lifecycle and discovery.

## Usage

Install the plugin-enabled release with
`rpi install rpi-node --github pi-rust/rpi-extension`. To run a local default
build, pass its shared library with `rpi --extension <library> --node`.
[Package catalog](../../catalog/packages.json)

```sh
rpi --node
rpi --node=discovery
rpi --node=help
```

The built-in discovery node emits one validated `node_ready` JSONL frame on
stdout and runs until piped stdin closes or the host stops. In a terminal, use
Ctrl+C to stop. Diagnostics go to stderr.
Its manifest advertises stdio discovery with an empty capability list. This
mode reports readiness and discards stdin input while waiting for EOF.
Each discovery start generates a fresh owner epoch and reuses the node ID stored in
`~/.rpi/agent/node/identity.json`. The identity must be a regular JSON file of
at most 4 KiB. Set `RPI_CODING_AGENT_DIR` to an absolute path to choose another
agent directory. The normal rpi model setup applies.
Run other service modes such as `--http`, `--mcp`, and `--acp` in separate
processes because the node claims exclusive stdio.

## Outbound clients

`rpi --node=browse` browses `_rpi-node._tcp.local.` once and emits a `node_browse` JSONL frame with `protocol`, `version` and `observations`. Clients verify the advertised identity before login.

`rpi --node=connect` takes one destination in `RPI_NODE_CONNECT_HOST` and `RPI_NODE_CONNECT_PORT`. Send a random 64-character hexadecimal password and a newline on piped stdin, then keep stdin open. The `node_connect` JSONL frame reports the local IPv4 loopback `port`, `protocol` and `version`. Use SOCKS5 with remote DNS, username `work` and the supplied password. The extension connects only to the specified host and port. Closing stdin releases the listener and its connections. Clients keep the target origin for HTTP cookies, TLS certificate verification and WebSocket upgrades.

## Supervised local services

Desktop launchers can invoke `rpi --node=service` with an absolute path to a
trusted, installed service executable in `RPI_NODE_SERVICE_EXECUTABLE`. The
launcher sends a single 64-character hexadecimal control token followed by a
newline on piped stdin and keeps the pipe open for the service lifetime.
`rpi-node` starts the executable with `--rpi-node-service` and passes the token
through a private stdin pipe. When it observes launcher EOF during handoff, it
cancels startup before launching the executable. The supervisor allows up to
five seconds to receive the launcher token and up to 25 seconds to receive
the executable's ready frame.

The supervisor writes a `node_service` frame with protocol `rpi-node` and
version `1` after handing off the token. The service writes one `node_ready`
frame once its listeners and state are ready. The supervisor validates the
frame and forwards the service's identity, bindings and capabilities. The
service owns those listeners and must use stderr for diagnostics. It should
release its listeners, state and any children when stdin closes.

On launcher EOF or host shutdown, the supervisor closes the service's stdin
and waits up to 11 seconds before terminating and reaping the service
process. The launcher retains ownership of final process-tree cleanup if a
service or the supervisor is unresponsive. Startup without a valid ready
frame and unexpected service exit return a nonzero status. RpiWork uses this
mode to expose its existing workspace and sharing controls through its private
loopback interface.

## Rust API

For an embedded node, implement `NodeExtension` and `NodeInstance` to supply
domain behavior. Start one `NodeHost` for the node with `start` or
`start_with_adapters` so its protocol adapters share the same instance and
owner epoch. Startup validates identity and manifest and shuts down an
instance whose capabilities differ from the manifest. `query` and `mutate`
validate requests and responses, and `subscribe` checks the cursor against the
current owner. Call `shutdown().await` to release the instance's resources.

`ready_line()` encodes the bounded stdio bootstrap frame. `discovery()` builds
the validated document from the bindings the caller wants to advertise. The
HTTP adapter owns the listener and HTTP policy, and the caller retains the
mDNS advertisement for the listener's lifetime. [Node architecture](../../docs/architecture/node-core.md) · [Host implementation](src/lib.rs)

Use `default-features = false` in a dependency for library-only builds. When
building several plugins together, Cargo can unify the `plugin` feature across
their dependencies. Callers that only need LAN discovery can depend directly
on `rpi-node-discovery`. [Discovery crate](../rpi-node-discovery/README.md)

## LAN discovery for Rust callers

`MdnsDiscoveryProvider` browses `_rpi-node._tcp.local.` and returns bounded,
normalized observations. It can also publish an HTTP endpoint using the same
mDNS daemon:

```rust,no_run
use rpi_node::{DiscoveryProvider, MdnsDiscoveryProvider, MDNS_SERVICE_TYPE};
use rpi_node_core::NodeIdentity;

let mdns = MdnsDiscoveryProvider::new()?;
let identity = NodeIdentity {
    node_id: "node-1".into(),
    owner_epoch: "epoch-1".into(),
};
let _advertisement = mdns.publish_http(&identity, 8080)?;
let observations = mdns.discover(MDNS_SERVICE_TYPE).await?;
```

The advertisement carries the HTTP locator, protocol and version, node ID and
owner epoch. Keep both the provider and the `MdnsAdvertisement` alive while
publishing. For each observation, fetch and validate `/.well-known/rpi-node`
and apply normal HTTP authentication and authorization.

The caller chooses when to create the provider and which HTTP port to advertise.
`publish_http` supplies a deterministic `.local.` hostname, and `publish` accepts
an explicit hostname.

## Verification

Run these from the workspace root.

```sh
cargo test --locked -p rpi-node
cargo build --locked -p rpi-node --lib
python3 packages/rpi-node/tests/native_smoke.py /path/to/rpi /path/to/library
```

The Rust tests cover host validation, registry behavior and concurrent identity
creation. The Python harness loads the built plugin into the supplied native
host to check flag handling, readiness, stable identity and EOF shutdown. On
Unix it also uses a fixture executable to exercise service handoff, readiness
relay and cleanup. [Rust tests](src/lib.rs) · [Native smoke](tests/native_smoke.py)
