# WorkrPi

[简体中文](README.md) · **English**

> WorkrPi is a Rust/GPUI desktop workbench with a Flutter mobile client.

[Latest release](https://github.com/pi-rust/rpi-work/releases/latest) · [All releases](https://github.com/pi-rust/rpi-work/releases) · [CI](https://github.com/pi-rust/rpi-work/actions/workflows/build.yml) · [Documentation](#documentation)

> This project is released under the [MIT License](LICENSE). Commercial plans, official services, and paid support are still being planned; the MIT grant itself permits commercial use. See the [legal and commercial status](docs/legal/licensing.md) for details.

## Release packages

The WorkrPi desktop release is packaged as `WorkrPi.zip`. Extract it and open the folder for your operating system and CPU architecture. Open `WorkrPi.app` on macOS, run `WorkrPi.exe` on Windows, or run `WorkrPi` on Linux.

The Android ARM64 app is published separately as `rpi-work-android-arm64.apk`.

## Run WorkrPi desktop from source

From the repository root:

```bash
task desktop
```

`task`, `task dev`, and `task dev:desktop` open the same native window. You can also launch directly with Cargo:

```bash
cargo run --locked --manifest-path apps/work-desktop/Cargo.toml
```

The desktop app checks for `rpi` and opens the local workspace by default. Run `task desktop -- --sample` to open the layout sample. Use `--connect` to connect to a running node:

```bash
task desktop -- --connect http://127.0.0.1:13031
```

Set `RPI_WORK_PASSWORD` in the environment or `.env.local` when the node requires authentication. GPUI supports plain-text prompts, streamed replies, and session recovery. See the [GPUI build notes](apps/work-desktop/README.md).

## Architecture

- [`apps/work-desktop`](apps/work-desktop) is the native desktop UI in a standalone Rust workspace.
- The Flutter client connects Android and iOS to a node using a one-time QR code. See the [mobile setup and build guide](apps/work-mobile/README.md).
- `work-client` and `work-viewmodel` provide the shared protocol client, session projection, transcript presentation, and theme tokens.
- `work-node-runtime`, `work-node-service`, and `work-node-host` own data, Agent execution, and authenticated transport.
- `work-cli` provides the CLI and the headless node entry point.
- `design/reui-message-layout/` is the visual and interaction reference. See the [migration record](docs/design/confirmed-workbench-migration.md).

## Development checks

Recommended checks:

```bash
cargo fmt --manifest-path apps/work-desktop/Cargo.toml -- --check
cargo test --manifest-path apps/work-desktop/Cargo.toml
cargo clippy --manifest-path apps/work-desktop/Cargo.toml --all-targets -- -D warnings
```

CLI examples:

```bash
cargo run --locked -p work-cli --bin rpi-work -- --help
cargo run --locked -p work-cli -- projects
cargo run --locked -p work-cli -- sessions
cargo run --locked -p work-cli -- watch SESSION_ID
```

Use `rpi-work install`, `update`, `remove`, and `list` to manage desktop plugins. Supported sources include GitHub, CDNs, custom directories, and local TAR archives. See [plugin commands and distribution sources](docs/guides/work-plugin-spec.md#命令行安装).

See [`Taskfile.yml`](Taskfile.yml), the [local build guide](docs/guides/ci-builds.md), and [testing and artifacts](docs/guides/testing-artifacts.md) for more development workflows.

## Security and privacy

- Do not commit node passwords, model keys, Android signing material, or update-signing keys.
- Treat sharing and Web listeners as trusted-network features; use HTTPS and additional network controls for public deployments.
- Android authorization QR codes are short-lived, single-use credentials; do not publish screenshots of them.
- Discovery only supplies candidate addresses; the client still verifies node identity, protocol, and health. Discovery is not authorization.
- Third-party resources remain subject to their own upstream licenses; see the inventory in [`assets/vendor`](assets/vendor).

## Contributing

Issues, documentation improvements, and pull requests are welcome. Before submitting code, run formatting checks, relevant tests, and Clippy. For Web, Android, or UI changes, include the platforms you verified and any uncovered boundaries.

- [Development standards](docs/guides/development-standards.md)
- [Project structure](docs/guides/project-structure.md)
- [Architecture overview](docs/architecture/overview.md)
- [Node connection](docs/guides/node-connection.md)
- [Updates and releases](docs/guides/automatic-updates.md)

## Documentation

- **Product and architecture**: [Product scope](docs/design/product-design.md) · [Architecture overview](docs/architecture/overview.md) · [Transport architecture](docs/architecture/transport.md) · [Node and session ownership](docs/design/node-session-ownership.md)
- **Usage and connection**: [Projects, sessions, and messages](docs/guides/codex-interactions.md) · [Node connection and QR](docs/guides/node-connection.md) · [ACP backends](docs/guides/acp-backends.md) · [Theme design](docs/guides/theme-design.md)
- **Resources and extensions**: [Extension architecture](docs/architecture/extensions.md) · [Native resource development](docs/guides/native-resource-authoring.md) · [Component composition](docs/architecture/component-composition.md)
- **Development and validation**: [Multi-platform builds](docs/guides/ci-builds.md) · [Automatic updates](docs/guides/automatic-updates.md) · [Testing and artifacts](docs/guides/testing-artifacts.md) · [Archive](docs/archive/README.md)

## Historical release

[Version v0.1.22](https://github.com/pi-rust/rpi-work/releases/tag/v0.1.22) uses Dioxus.
