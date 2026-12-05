# rpi-host

[简体中文](README.zh-CN.md)

Use the optional `host` tool to manage an operator-started shared rpi Host over authenticated Unix IPC. The remote Host owns Agents, Sessions, and transcripts. This crate builds a native extension from source and uses `rpi-extcore::shared_host` for authentication and command exchange.

## Load the management extension

Start the Host with its private configuration. Build this crate from the workspace root, then launch a management CLI with the configuration's absolute path. This example uses macOS. Linux builds `librpi_host.so`.

```sh
cargo build --locked -p rpi-host
RPI_SHARED_HOST_CONFIG=/absolute/private/host.json   rpi --local-only --extension /absolute/build/librpi_host.dylib --tools host
```

The file supplies `socket_path`, `host_id`, and `token`. It must be a private regular file owned by the effective user. The extension reads it at registration. Restart the management CLI to apply a configuration change. The management CLI must support `x-rpi-result-envelope: 1`. The remote Host independently advertises its capabilities. The `result` operation requires the wire v1.5 `results` capability.

## Inspect and reconcile

Pass one typed `command` to `host`. `status`, `list`, `inspect`, and `profiles` read Host state. `list` and `profiles` support explicit pagination. `submit` requires an Agent ID, a stable `request_id`, and a prompt. Read admission and execution with `receipt` and fetch the bounded final text with `result`.

```json
{"command":{"op":"status"}}
```

Administrative requests include the original scope, request ID, owner epoch, and action. Check the returned native outcome before treating an operation as successful. If the call reports `outcome_unknown`, query the original receipt using its returned reconciliation command before considering a retry. The connection receives the authority in the configured credential, so enable the tool explicitly for the approved management Agent.

[Tool schema](src/schema.json) · [Result interface](docs/result-interface.md) · [Source and native verification in Chinese](README.zh-CN.md#验证)
