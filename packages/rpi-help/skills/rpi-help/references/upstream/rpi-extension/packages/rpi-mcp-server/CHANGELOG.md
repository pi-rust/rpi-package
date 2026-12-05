# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.7](https://github.com/pi-rust/rpi-extension/compare/rpi-mcp-server-v0.1.6...rpi-mcp-server-v0.1.7) - 2026-12-04

### Other

- refresh bilingual crate READMEs and complete the extension catalog ([#336](https://github.com/pi-rust/rpi-extension/pull/336))

## [0.1.6](https://github.com/pi-rust/rpi-extension/compare/rpi-mcp-server-v0.1.5...rpi-mcp-server-v0.1.6) - 2026-11-30

### Fixed

- *(mcp)* recheck HTTP sessions before idle retirement ([#207](https://github.com/pi-rust/rpi-extension/pull/207))
- *(mcp)* isolate replies by transport request ([#204](https://github.com/pi-rust/rpi-extension/pull/204))
- *(mcp)* end HTTP readers when their session stops ([#203](https://github.com/pi-rust/rpi-extension/pull/203))
- *(mcp)* resume the original SSE stream on GET ([#202](https://github.com/pi-rust/rpi-extension/pull/202))
- *(mcp)* return session capacity when startup is cancelled ([#206](https://github.com/pi-rust/rpi-extension/pull/206))
- *(mcp)* route POST resumption before dispatch ([#201](https://github.com/pi-rust/rpi-extension/pull/201))
- *(mcp)* register cancellation before dispatching tools ([#187](https://github.com/pi-rust/rpi-extension/pull/187))
- *(mcp)* recover standalone SSE from retained events ([#205](https://github.com/pi-rust/rpi-extension/pull/205))
- *(mcp)* drain HTTP replies while forwarding batches ([#200](https://github.com/pi-rust/rpi-extension/pull/200))
- *(mcp)* bound stdio writer shutdown under backpressure ([#186](https://github.com/pi-rust/rpi-extension/pull/186))
- *(mcp)* report incomplete HTTP replies as failures ([#193](https://github.com/pi-rust/rpi-extension/pull/193))
- *(mcp)* enforce the SSE replay byte budget ([#199](https://github.com/pi-rust/rpi-extension/pull/199))
- *(mcp)* retire native backend after run event loss ([#194](https://github.com/pi-rust/rpi-extension/pull/194))
- *(mcp)* preserve settlement-driven resource updates ([#197](https://github.com/pi-rust/rpi-extension/pull/197))
- *(mcp)* preserve HTTP response IDs across JSON types ([#192](https://github.com/pi-rust/rpi-extension/pull/192))
- *(mcp)* close WebSockets when outbound responses are lost ([#191](https://github.com/pi-rust/rpi-extension/pull/191))
- *(mcp)* stop SSE responses when replay falls behind ([#190](https://github.com/pi-rust/rpi-extension/pull/190))

### Other

- *(mcp)* wake HTTP dispatch when frames arrive ([#208](https://github.com/pi-rust/rpi-extension/pull/208))
- *(mcp)* bound streamed tool result accumulation ([#188](https://github.com/pi-rust/rpi-extension/pull/188))

## [0.1.5](https://github.com/pi-rust/rpi-extension/compare/rpi-mcp-server-v0.1.4...rpi-mcp-server-v0.1.5) - 2026-11-29

### Fixed

- *(mcp)* keep prompt settlement responsive during elicitation ([#149](https://github.com/pi-rust/rpi-extension/pull/149))
- harden session replay and retirement ([#144](https://github.com/pi-rust/rpi-extension/pull/144))

## [0.1.4](https://github.com/pi-rust/rpi-extension/compare/rpi-mcp-server-v0.1.3...rpi-mcp-server-v0.1.4) - 2026-11-28

### Other

- updated the following local packages: rpi-extcore

## [0.1.3](https://github.com/pi-rust/rpi-extension/compare/rpi-mcp-server-v0.1.2...rpi-mcp-server-v0.1.3) - 2026-11-27

### Other

- *(release)* prepare workspace-wide SDK 0.31.0 release ([#124](https://github.com/pi-rust/rpi-extension/pull/124))

## [0.1.1](https://github.com/pi-rust/rpi-extension/compare/rpi-mcp-server-v0.1.0...rpi-mcp-server-v0.1.1) - 2026-11-25

### Other

- updated the following local packages: rpi-extcore
