# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.6](https://github.com/pi-rust/rpi-extension/compare/rpi-background-tasks-v0.1.5...rpi-background-tasks-v0.1.6) - 2026-12-04

### Other

- refresh bilingual crate READMEs and complete the extension catalog ([#336](https://github.com/pi-rust/rpi-extension/pull/336))

## [0.1.5](https://github.com/pi-rust/rpi-extension/compare/rpi-background-tasks-v0.1.4...rpi-background-tasks-v0.1.5) - 2026-11-30

### Fixed

- *(background-tasks)* serialize job settlement with snapshot append ([#226](https://github.com/pi-rust/rpi-extension/pull/226))

## [0.1.4](https://github.com/pi-rust/rpi-extension/compare/rpi-background-tasks-v0.1.0...rpi-background-tasks-v0.1.4) - 2026-11-27

### Other

- *(release)* prepare workspace-wide SDK 0.31.0 release ([#124](https://github.com/pi-rust/rpi-extension/pull/124))

### Fixed

- Keep both tools available if optional `/jobs` registration fails; clarify the
  active-session capability requirement and cross-session switch diagnostics.
- Bound the command identity query to one newest snapshot instead of reading
  the session's entire background-task snapshot history.

### Added

- `/jobs` command face (host bridge): `list` / `tail <jobId> [lines]` /
  `kill <jobId>` mirror the tool actions so an embedding host can cancel a job
  without a model turn. Session scoping uses the host's live branch context
  (`GetSessionBranch` pins the active `sessionId`) compared with the live job
  owner — never caller input or inheritable snapshot rows. Another session's
  id is refused, a host without a reported session id fails closed, and after a
  reload only the live table is listed/actionable. A command `kill` settles the
  row and appends the `cancelled` snapshot through the same `settle` path as
  the tool

## [0.1.0](https://github.com/pi-rust/rpi-package/releases/tag/rpi-background-tasks-v0.1.0) - 2026-11-10

### Added

- *(node)* add protocol-neutral node host core ([#249](https://github.com/pi-rust/rpi-package/pull/249))
- add rpi-background-tasks (background jobs + jobs inspector)

### Fixed

- *(background-tasks)* cover Windows fixtures and settled tree shutdown
- *(background-tasks)* reap what shutdown terminates, and clean up a failed attach
- *(background-tasks)* bind each job to the session that started it
- *(background-tasks)* own the process tree, and run under the same shell as bash
- *(background-tasks)* bound the output read, not just the retained output

### Added

- `background` tool: starts a shell command, returns immediately with a job id,
  and captures stdout/stderr through drain threads so the child never blocks on
  a full pipe buffer.
- `jobs` tool with `list`, `tail`, and `kill` actions.
- `background-tasks` custom session snapshots on every status change, carrying a
  self-contained `{"jobs":[{"status":…}]}` list so a supervising UI can tell
  whether a session still has running work.
- Terminal statuses (`completed`, `failed`) recorded by a watcher thread, so
  status is correct without polling from a tool.
- `SessionShutdown` marks still-running jobs as `interrupted`, terminates retained
  process trees for settled jobs, and appends a final snapshot.
- Bounded per-job output retention (500 lines / 256 KiB) with truncation
  reporting in `tail`.
