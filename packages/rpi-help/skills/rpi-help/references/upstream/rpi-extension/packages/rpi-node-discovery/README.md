# rpi-node-discovery

[简体中文](README.zh-CN.md)

Rust library for discovering and advertising rpi nodes on a LAN over mDNS.
Depend on this crate directly when the caller owns the listener or browser.
`rpi-node` re-exports `DiscoveryProvider`, `MdnsDiscoveryProvider` and
`MdnsAdvertisement` for callers using its node host.

## Browse and resolve

Call `discover(MDNS_SERVICE_TYPE)` with `_rpi-node._tcp.local.` or pass an
empty target to use that service type. A provider starts browsing on its first
request and retains up to 128 observations. Later requests drain updates and
withdrawals from the same browse, then return the observations still retained.
`new()` uses a two-second discovery window. `with_timeout` accepts an explicit
nonzero window.

Resolved observations currently use an IPv4 HTTP origin and a discovery path,
with optional identity and owner epoch from the advertisement. Clients fetch
and validate the full `/.well-known/rpi-node` document before selecting a
binding. The connecting application handles endpoint trust, authentication and
authorization. [Provider implementation](src/lib.rs) · [Node discovery architecture](../../docs/architecture/node-core.md)

## Advertise an existing listener

Use `publish_http(&identity, port)` once the HTTP listener is ready. It derives
a `.local.` hostname from the node ID. Use `publish(&identity, port, hostname)`
to provide a hostname explicitly. The advertised service carries the port and
TXT fields `protocol`, `version`, `node_id`, `owner_epoch` and `path`. The full
manifest and capabilities come from the HTTP document.

Keep both the provider and the returned `MdnsAdvertisement` alive while the
listener is advertised. `stop()` or dropping the handle requests withdrawal.
Dropping the provider shuts down its mDNS daemon. See the Rust example in the
node host README. [mDNS usage example](../rpi-node/README.md#lan-discovery-for-rust-callers)

Run the default tests from the workspace root to check DNS-safe names. The
ignored test publishes and withdraws a fixture advertisement on IPv4
multicast loopback and checks that repeated discovery tracks both changes.
[Provider tests](src/lib.rs)

```sh
cargo test --locked -p rpi-node-discovery
cargo test --locked -p rpi-node-discovery -- --ignored
```
