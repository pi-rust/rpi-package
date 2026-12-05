# work-component-api

Versioned, transport-neutral **custom UI packages** and a node-owned capability
registry. This crate does not start another agent/session owner and does not
define or replace rpi's native extension ABI.

Packages contain a manifest, complete custom HTML documents and a content digest.
Settings panels are loaded only when opened. The same package contract is used
for bundled and downloaded panels. `Host` validates and persists packages using
atomic publication without overwriting existing identities. Requested capability
names are separate from explicit installation grants. A host capability's local
owner restriction cannot be weakened by a package manifest.

The client runs each document in `sandbox="allow-scripts"` without same-origin
access. The shared bridge applies a restrictive CSP, establishes a source-checked
MessageChannel, bounds requests, forwards declared actions, supplies theme tokens
and closes channels when the frame is removed. Host callbacks must validate their
arguments and implement policy; UI checks are not authorization.

The SHA-256 is a content identity/integrity check, not publisher authentication.
Installing a user-supplied package requires explicit review of its identity and
grants. Downloads must not carry node cookies or credentials.

The node component installer accepts self-contained HTML entries for the `settings`
slot. The Bundle schema retains an optional native runtime descriptor with
per-platform HTTPS URLs, sizes, and hashes. The desktop plugin installer uses a
separate Bundle validator for `inspector.tabs` entries and requires an absent
runtime descriptor. GPUI renders empty-action bundles as native rich text.
On macOS, action-bearing bundles run in a scoped inspector WebView after the
user grants their capabilities for that archive digest. See the Work architecture
for both consumers.
[Component composition](../../../docs/architecture/component-composition.md)

Run `cargo test -p work-component-api` for persistence, validation and capability tests.
