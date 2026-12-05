# Changelog

## [Unreleased]

## [0.1.2](https://github.com/pi-rust/rpi-extension/compare/rpi-mess-v0.1.1...rpi-mess-v0.1.2) - 2026-12-04

### Added

- *(a2a)* serve native and Mess text tasks through a shared adapter ([#332](https://github.com/pi-rust/rpi-extension/pull/332))
- *(node)* register rpi --node as an installable extension ([#254](https://github.com/pi-rust/rpi-extension/pull/254))

### Fixed

- *(mess)* bound the first room replay read ([#333](https://github.com/pi-rust/rpi-extension/pull/333))
- *(mess)* batch room replay and reserve database capacity ([#176](https://github.com/pi-rust/rpi-extension/pull/176))

### Other

- refresh bilingual crate READMEs and complete the extension catalog ([#336](https://github.com/pi-rust/rpi-extension/pull/336))

## [0.1.1](https://github.com/pi-rust/rpi-extension/compare/rpi-mess-v0.1.0...rpi-mess-v0.1.1) - 2026-11-30

### Fixed

- *(mess)* bound task pagination and claim queries ([#171](https://github.com/pi-rust/rpi-extension/pull/171))

## [0.1.0](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-mess-v0.1.0) - 2026-11-29

### Added

- *(mess)* add self-hosted rooms and node standby replication ([#158](https://github.com/pi-rust/rpi-extension/pull/158))

- Add self-hosted rooms with invitation-based membership, native rpi chat commands, saved unread positions, and LAN discovery.
- Add isolated Agent mentions and queued tasks with durable progress threads.
- Add SQLite snapshots, planned migration, and periodic standby replication over OpenSSH.
