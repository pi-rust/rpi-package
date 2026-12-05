# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.21](https://github.com/pi-rust/rpi-extension/compare/rpi-subagents-v0.1.20...rpi-subagents-v0.1.21) - 2026-12-04

### Added

- make subagent task byte limits configurable ([#343](https://github.com/pi-rust/rpi-extension/pull/343))

### Other

- refresh bilingual crate READMEs and complete the extension catalog ([#336](https://github.com/pi-rust/rpi-extension/pull/336))

## [0.1.20](https://github.com/pi-rust/rpi-extension/compare/rpi-subagents-v0.1.19...rpi-subagents-v0.1.20) - 2026-11-29

### Other

- Fix subagent schema ownership and unlimited-turn display ([#155](https://github.com/pi-rust/rpi-extension/pull/155))
- Stream delegate text and estimated progress during refresh ([#156](https://github.com/pi-rust/rpi-extension/pull/156))

## [0.1.19](https://github.com/pi-rust/rpi-extension/compare/rpi-subagents-v0.1.18...rpi-subagents-v0.1.19) - 2026-11-27

### Other

- *(release)* prepare workspace-wide SDK 0.31.0 release ([#124](https://github.com/pi-rust/rpi-extension/pull/124))
- Use independent runs for subagent delegation ([#121](https://github.com/pi-rust/rpi-extension/pull/121))

## [0.1.15](https://github.com/pi-rust/rpi-package/compare/rpi-subagents-v0.1.14...rpi-subagents-v0.1.15) - 2026-11-06

### Fixed

- *(release)* publish musl builds for non-voice extensions ([#222](https://github.com/pi-rust/rpi-package/pull/222))

## [0.1.14](https://github.com/pi-rust/rpi-package/compare/rpi-subagents-v0.1.13...rpi-subagents-v0.1.14) - 2026-11-06

### Other

- honor per-crate musl support matrix ([#215](https://github.com/pi-rust/rpi-package/pull/215))

## [0.1.12](https://github.com/pi-rust/rpi-package/compare/rpi-subagents-v0.1.11...rpi-subagents-v0.1.12) - 2026-11-01

### Fixed

- *(subagents)* emit cumulative tool progress snapshots

### Fixed

- Send cumulative `delegate_task` text progress snapshots instead of individual
  child deltas, so snapshot-replacing tool displays retain earlier output.
  Coalesce available deltas once per plugin poll and keep the final structured
  report, output limits and cancellation lifecycle unchanged.

## [0.1.11](https://github.com/pi-rust/rpi-package/compare/rpi-subagents-v0.1.10...rpi-subagents-v0.1.11) - 2026-10-31

### Fixed

- *(tools)* clarify guidance and complete parameter schemas ([#135](https://github.com/pi-rust/rpi-package/pull/135))

## [0.1.7](https://github.com/pi-rust/rpi-package/compare/rpi-subagents-v0.1.6...rpi-subagents-v0.1.7) - 2026-10-17

### Added

- *(release)* add package-only backfill and prebuilt distribution

### Fixed

- harden subagent lifecycle and integrations

### Other

- Merge main into feature-1014 and preserve release compatibility
- Merge main into feature-1014 and preserve ACP integration checks
- *(release)* use reusable release assets workflow

### Added

- Run `delegate_task` through the host-managed `ChildAgent` lifecycle with
  streaming progress, independent ephemeral sessions, current provider/model
  binding and project cwd/tool inheritance.
- Reuse the parent's permission hook and interactive UI directly; retain
  explicit headless denial instead of bypassing permissions.
- Bound streamed/final output, partial events, concurrent tasks, turns and
  timeout; clean up on parent end/cancellation, session switch and plugin reload.
- Join plugin workers before tool destruction can release the DLL keepalive.
- Verify cancelled invocations can reclaim children without starting new work,
  repeated cancellation reuses capacity, and dropped harnesses release their
  provider/plugin bindings. Host driver fixes deliver live progress and retain
  background provider/approval capacity until foreign work actually exits.

### Changed

- Require a host supporting ChildAgent (action 24). Remove the old subprocess
  RPC implementation and `RPI_SUBAGENT_BIN`; unsupported hosts now receive an
  explicit diagnostic instead of a default-config fallback.

### Fixed

- Bind workers to the current tool invocation's opaque handle/capability rather
  than a DLL-global registration pointer, keeping repeated registrations and
  failed-reload rollback isolated. Reject delegation from child aliases.

## [0.1.6](https://github.com/pi-rust/rpi-package/compare/rpi-subagents-v0.1.5...rpi-subagents-v0.1.6) - 2026-10-14

### Other

- update Cargo.toml dependencies

## [0.1.5](https://github.com/pi-rust/rpi-package/compare/rpi-subagents-v0.1.4...rpi-subagents-v0.1.5) - 2026-10-14

### Added

- *(webui)* integrate Open WebUI and publish versioned extensions ([#4](https://github.com/pi-rust/rpi-package/pull/4))
