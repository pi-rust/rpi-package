# rpi-a2a-core

[简体中文](README.zh-CN.md)

Embeddable Axum router for inbound text tasks over A2A 1.0 JSON-RPC. Call
`rpi_a2a_core::router(AgentConfig, Arc<dyn TaskBackend>)` and mount the returned
router on the application's listener. Set `AgentConfig::endpoint` to the full
externally reachable URL for `POST /a2a`. The URL must use HTTPS or loopback HTTP
and omit credentials, query and fragment. The embedding service owns the bind
address, TLS termination and listener shutdown.

The router serves a public Agent Card at `GET /.well-known/agent-card.json`.
It authenticates `POST /a2a` with one configured bearer and handles request
validation, task state and artifact encoding, and JSON-RPC errors. Send one
`Authorization: Bearer <token>` header, `Content-Type: application/json` and
`A2A-Version: 1.0` with each POST. The router admits bodies up to 256 KiB and
executes batches of up to 16 entries sequentially. Notifications are dispatched
without a JSON-RPC reply. A request with no replies returns HTTP `204`.

## JSON-RPC operations

| Method | Contract |
| --- | --- |
| `SendMessage` | Accepts one `ROLE_USER` message with a `messageId` and 1–64 text parts, joined by newlines. The joined text is limited to 64 KiB. Returns `result.task`. |
| `GetTask` | Takes `params.id` and returns the backend's current task directly in `result`, with a text artifact when available. |
| `CancelTask` | Takes `params.id` and calls `TaskBackend::cancel`. The default implementation returns an unsupported-operation error. |

Set `configuration.returnImmediately` on `SendMessage` to return the submitted
task without waiting for settlement. By default the router polls the backend
every 400 ms after submission while the task is submitted or working, for up to
120 seconds. Each router admits up to 16 simultaneous waiting submissions. A
wait timeout leaves task execution with the backend. Retry with the same
`messageId` and text when the backend provides deduplication.

The protocol scope is single-message text tasks. Streaming, subscriptions,
`ListTasks`, extended cards, push notification configuration and multi-turn
contexts are unsupported.

## Backend ownership

Implement `TaskBackend::submit` and `TaskBackend::get` with the application's
task store and execution policy. The backend owns task identity, deduplication,
state transitions, capacity, persistence and cancellation. The native service
implements cancellation and keeps records in memory. Mess maps A2A submissions
to durable SQLite room assignments and uses a separate Agent worker to run them.
Each service defines the task scope accessible with its bearer.
[Native service](../rpi-a2a/README.md) · [Mess backend](../rpi-mess/README.md#expose-a-room-agent-over-a2a)

## Verification

Run `cargo test --locked -p rpi-a2a-core`. The [router fixture](src/tests.rs)
exercises public discovery, bearer and version checks, immediate and waiting
submission, and lookup with a text artifact or task-not-found error.
