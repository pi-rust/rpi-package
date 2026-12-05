# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.5](https://github.com/pi-rust/rpi-extension/compare/rpi-node-v0.1.4...rpi-node-v0.1.5) - 2026-12-04

### Other

- updated the following local packages: rpi-stdio, rpi-node-core, rpi-node-discovery

## [0.1.4](https://github.com/pi-rust/rpi-extension/compare/rpi-node-v0.1.3...rpi-node-v0.1.4) - 2026-12-04

### Added

- List nearby nodes with `rpi --node=browse` and carry outgoing WorkrPi connections with `rpi --node=connect`.

## [0.1.3](https://github.com/pi-rust/rpi-extension/compare/rpi-node-v0.1.2...rpi-node-v0.1.3) - 2026-12-02

### Added

- Supervise a local node service with `rpi --node=service`, relay its validated readiness frame and wait for the service to shut down.

## [0.1.2](https://github.com/pi-rust/rpi-extension/compare/rpi-node-v0.1.1...rpi-node-v0.1.2) - 2026-12-01

### Added

- Installable native plugin that registers `rpi --node` and emits a stdio discovery frame.

## [0.1.1](https://github.com/pi-rust/rpi-extension/compare/rpi-node-v0.1.0...rpi-node-v0.1.1) - 2026-11-27

### Other

- *(release)* prepare workspace-wide SDK 0.31.0 release ([#124](https://github.com/pi-rust/rpi-extension/pull/124))

## [0.1.0](https://github.com/pi-rust/rpi-package/releases/tag/rpi-node-v0.1.0) - 2026-11-10

### Added

- *(node)* add LAN mDNS discovery
- *(node)* add protocol-neutral node host core ([#249](https://github.com/pi-rust/rpi-package/pull/249))

### Other

- *(node)* clarify mDNS advertisement setup
