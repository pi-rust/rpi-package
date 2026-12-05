# rpi-a2a

[简体中文](README.zh-CN.md)

Serve text tasks over A2A 1.0 JSON-RPC. The standalone `rpi-a2a` executable and native `rpi --a2a` extension share a loopback listener and an in-memory task backend. The backend owns admission, task records and worker shutdown. It uses `rpi-extcore::HostSession` to start one native RPC child per task and settle its run. Agent Card discovery, bearer authentication and JSON-RPC handling come from the shared router. [Router contract](../rpi-a2a-core/README.md) · [Mess setup](../rpi-mess/README.md#expose-a-room-agent-over-a2a)

## Start a native agent

Once a prebuilt release is available, install the extension with `rpi install rpi-a2a --github pi-rust/rpi-extension` and start it with `rpi --a2a`. Set `RPI_A2A_TOKEN` to a private bearer token and select an exact provider and model ID configured in your native rpi.

To build the extension and binary from a checkout, run `cargo build --locked -p rpi-a2a`. The following example loads the local build on macOS.

```sh
export RPI_A2A_PROVIDER=anthropic
export RPI_A2A_MODEL=claude-sonnet-4-5
rpi --extension "$PWD/target/debug/librpi_a2a.dylib" --a2a
```

On Linux the library is `librpi_a2a.so` and on Windows it is `rpi_a2a.dll`. To run the standalone executable use `target/debug/rpi-a2a` with the same environment. `--help` lists overrides, including the path to the native rpi executable. The plugin reads configuration from `RPI_A2A_*`, claims the host lifecycle through `StdioLifecycle` and launches the same executable that loaded it. Run `--a2a` on its own. The plugin rejects it alongside `--acp`, `--http`, `--mcp`, `--node`, `--server`, `--web`, `--webserver` or `--webui`. Each task starts with a fresh temporary directory and an exact resource selection with no tools, skills or extensions.

`RPI_A2A_LISTEN` defaults to `127.0.0.1:17841`. For remote callers put an HTTPS reverse proxy in front of the loopback listener and set `RPI_A2A_ORIGIN` to its public HTTPS origin. `RPI_A2A_NAME` sets the name on the public Agent Card. All callers holding a service's bearer share the same task scope.

## Send a task

Fetch `/.well-known/agent-card.json` and use the advertised JSON-RPC endpoint. This example submits a task asynchronously. `GetTask` takes its `id` and returns the current status and any text artifact. Omitting `returnImmediately` waits up to 120 seconds for the task to settle after submission. If that wait expires, resubmit the same message ID and text with `returnImmediately` to recover its task ID.

```sh
curl -fsS http://127.0.0.1:17841/a2a \
  -H "Authorization: Bearer $RPI_A2A_TOKEN" \
  -H 'A2A-Version: 1.0' -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"SendMessage","params":{"message":{"messageId":"example-1","role":"ROLE_USER","parts":[{"text":"Explain what a task lease does."}]},"configuration":{"returnImmediately":true}}'
```

The backend admits up to four workers and returns a busy error when they are all occupied. Each worker has 90 seconds for the native run after startup. `CancelTask` returns the canceled state after native cleanup. Service shutdown closes admission, cancels active workers and waits for their cleanup. An HTTP disconnect leaves an accepted task running.

The backend retains up to 256 task records. When capacity is reached the oldest settled record and its message-ID association expire. Retrying a retained `messageId` with the same text returns its task. Reusing it with different text returns a conflict. Restarting clears all records. The shared router supports one text request per task. [Supported operations](../rpi-a2a-core/README.md#json-rpc-operations)

## Verification

Build the A2A and Mess packages, run their Rust tests and exercise both backends with the native HTTPS harness. The harness starts a local model fixture and a real native rpi. On macOS the final command also exercises the native plugin flag.

```sh
cargo test --locked -p rpi-a2a-core -p rpi-a2a -p rpi-mess
cargo build --locked -p rpi-a2a -p rpi-mess
python3 packages/rpi-mess/tests/native_https.py --a2a target/debug/rpi-a2a
python3 -B packages/rpi-a2a/tests/native.py --plugin target/debug/librpi_a2a.dylib
```
