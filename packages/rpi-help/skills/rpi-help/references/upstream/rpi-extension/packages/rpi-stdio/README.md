# rpi-stdio

[简体中文](README.zh-CN.md)

Byte-oriented stdout support for Tokio adapters that exclusively own their
standard streams. `rpi_stdio::stdout()` returns an `Output` implementing
`AsyncWrite`. On Unix it uses a nonblocking duplicate of an inherited stdout
pipe. On Windows it uses a duplicated pipe handle in nonblocking mode with
short timed retries under backpressure. Other stdout destinations use Tokio’s
stdout path. Dropping the pipe output attempts to restore its original flags
or mode.

Pass caller-serialized bytes to `write_frame` with a `watch::Receiver<bool>`
that becomes `true` at input EOF and a `WriteTimeouts` policy. `live: None`
allows backpressure while input is open. Observing EOF starts the `after_eof`
budget for a pending write or flush. Each successful partial write starts a
fresh idle budget for the next operation, so a reader making progress can take
longer than the configured timeout to receive a complete frame.

The caller owns serialization, frame boundaries, queues and connection
shutdown. If a write times out or is canceled, the caller must account for
bytes already sent and close an unusable protocol stream. ACP and the MCP
server use this helper for output while retaining their own framing and
shutdown policies. [Runtime ownership](../../docs/architecture/extension-core.md#ownership)

Run `cargo test --locked -p rpi-stdio` to check the live and post-EOF idle
budgets and continued writing to a slow reader after EOF. On Unix and Windows,
the tests also exercise cancellation while writing to an unread OS pipe.
[Timeout fixtures](src/write.rs) · [Pipe fixture](src/lib.rs)
