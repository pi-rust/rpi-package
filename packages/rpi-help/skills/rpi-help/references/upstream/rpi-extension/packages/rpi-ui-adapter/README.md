# rpi-ui-adapter

[简体中文](README.zh-CN.md)

Connect rpi to an existing Open WebUI instance. The adapter installs a managed Pipe, bridges its events to ACP, and starts an ACP process for native rpi sessions. Open WebUI 0.12.2 is the documented integration.

## Install and connect

Install both extensions and configure a model in native rpi.

```sh
rpi install rpi-acp --github pi-rust/rpi-extension
rpi install rpi-ui-adapter --github pi-rust/rpi-extension
rpi --webui=openwebui
```

From the project directory, the first run creates `.rpi/webui/openwebui.json` and exits when the file is missing. Set the instance URL and supply an administrator token through `OPENWEBUI_TOKEN` or the configured `tokenEnv`.

```json
{"url":"http://127.0.0.1:8080","tokenEnv":"OPENWEBUI_TOKEN"}
```

Run the same command again. Administrator access is needed to install or update the managed Pipe. With the same settings on later starts, the adapter can reuse `.rpi/webui/.state/openwebui.json`. An unmanaged Function with the same name is preserved.

`url` is the address rpi uses to reach Open WebUI. `adapter.url` is the address the Open WebUI backend uses to reach rpi. When Open WebUI runs in Docker, set a URL reachable from the container. The default `adapter.bind` is `127.0.0.1:5234`. A wildcard bind requires an explicit reachable `adapter.url`.

## Conversations and permissions

The adapter streams text and thinking and maps tool results to expandable cards. It reuses a saved ACP session when the user, chat, and conversation prefix match. Edits or retries can start a fresh session using the visible text history. The current adapter handles text chats. Keep both Open WebUI's session index and rpi's ACP history to preserve reopen behavior.

The default `permissions` mode is `ask`. It maps actual ACP permission requests to confirmation dialogs. `deny` cancels them and `bypass` selects an allow option. These settings apply to permissions the Agent requests.

```sh
cargo test --locked -p rpi-ui-adapter
```

[Docker and configuration examples in Chinese](README.zh-CN.md#open-webui-在-dockerrpi-在容器外) · [ACP bridge](../rpi-acp/README.md)
