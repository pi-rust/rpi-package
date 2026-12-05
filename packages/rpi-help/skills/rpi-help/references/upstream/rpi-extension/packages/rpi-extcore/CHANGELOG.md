# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.2.22](https://github.com/pi-rust/rpi-extension/compare/rpi-extcore-v0.2.21...rpi-extcore-v0.2.22) - 2026-12-04

### Added

- *(web)* related-files tab — session file tool records in the project panel ([#345](https://github.com/pi-rust/rpi-extension/pull/345))
- *(web)* smart session naming in Settings, on by default, with a naming-model picker ([#340](https://github.com/pi-rust/rpi-extension/pull/340))
- *(web)* add platform guidance and verified file presentation ([#330](https://github.com/pi-rust/rpi-extension/pull/330))
- *(web)* smart session naming at prompt, compact and fork anchors ([#169](https://github.com/pi-rust/rpi-extension/pull/169))

### Fixed

- *(extcore)* keep retirement and settlement writes off async workers ([#348](https://github.com/pi-rust/rpi-extension/pull/348))
- *(events)* share retained SSE replay payloads ([#174](https://github.com/pi-rust/rpi-extension/pull/174))
- *(extcore)* preserve registry atomic-write ownership ([#322](https://github.com/pi-rust/rpi-extension/pull/322))
- *(acp)* reuse the transcript selected for legacy load ([#320](https://github.com/pi-rust/rpi-extension/pull/320))
- *(extcore)* reject duplicate native transcript header keys ([#315](https://github.com/pi-rust/rpi-extension/pull/315))
- *(extcore)* bound legacy saved-session discovery ([#314](https://github.com/pi-rust/rpi-extension/pull/314))
- *(extcore)* preserve whitespace in Git status paths ([#304](https://github.com/pi-rust/rpi-extension/pull/304))
- *(extcore)* require a child directory for catalog-only projects ([#302](https://github.com/pi-rust/rpi-extension/pull/302))
- *(extcore)* own and clean up project catalog staging files ([#300](https://github.com/pi-rust/rpi-extension/pull/300))
- *(extcore)* isolate project catalogs for custom session registries ([#301](https://github.com/pi-rust/rpi-extension/pull/301))
- *(extcore)* restore metadata for explicitly configured projects ([#299](https://github.com/pi-rust/rpi-extension/pull/299))
- *(extcore)* validate run timing snapshots and reuse their checkpoints ([#298](https://github.com/pi-rust/rpi-extension/pull/298))
- *(extcore)* release session admission while scanning run timings ([#293](https://github.com/pi-rust/rpi-extension/pull/293))
- *(extcore)* wait for timing capacity before session admission ([#292](https://github.com/pi-rust/rpi-extension/pull/292))
- *(extcore)* allow naming after a native host is replaced ([#289](https://github.com/pi-rust/rpi-extension/pull/289))
- *(extcore)* keep attached area preferences in memory ([#288](https://github.com/pi-rust/rpi-extension/pull/288))
- *(extcore)* use the native Host area entry point ([#287](https://github.com/pi-rust/rpi-extension/pull/287))
- *(extcore)* keep attached area title changes in memory ([#286](https://github.com/pi-rust/rpi-extension/pull/286))
- *(extcore)* bind automatic naming jobs to the native host lifetime ([#285](https://github.com/pi-rust/rpi-extension/pull/285))
- *(extcore)* scope compaction naming history to each live watcher ([#284](https://github.com/pi-rust/rpi-extension/pull/284))
- *(extcore)* pin automatic naming to the compaction entry ([#283](https://github.com/pi-rust/rpi-extension/pull/283))
- *(extcore)* keep only copied prompts in fork naming context ([#276](https://github.com/pi-rust/rpi-extension/pull/276))
- *(extcore)* scope naming compactions to the live branch ([#275](https://github.com/pi-rust/rpi-extension/pull/275))
- *(extcore)* reuse validated compaction transcript locations ([#273](https://github.com/pi-rust/rpi-extension/pull/273))
- *(extcore)* bound queued session naming work ([#266](https://github.com/pi-rust/rpi-extension/pull/266))
- *(extcore)* offload compaction directory resolution ([#264](https://github.com/pi-rust/rpi-extension/pull/264))
- *(extcore)* preserve compaction at the transcript tail boundary ([#263](https://github.com/pi-rust/rpi-extension/pull/263))
- *(extcore)* name sessions from accepted prompts only ([#262](https://github.com/pi-rust/rpi-extension/pull/262))
- *(extcore)* cancel and join session naming on shutdown ([#261](https://github.com/pi-rust/rpi-extension/pull/261))
- *(naming)* carry the naming instruction on stdin, not --system-prompt ([#255](https://github.com/pi-rust/rpi-extension/pull/255))
- *(httpcore)* separate upload payload and multipart limits ([#247](https://github.com/pi-rust/rpi-extension/pull/247))
- *(extcore)* preserve Local Host settlement while draining ([#240](https://github.com/pi-rust/rpi-extension/pull/240))
- *(extcore)* release queued fork and clone capacity on cancellation ([#241](https://github.com/pi-rust/rpi-extension/pull/241))
- *(extcore)* release idle reaper ownership between ticks ([#236](https://github.com/pi-rust/rpi-extension/pull/236))
- *(extcore)* cancel session starts before lifecycle admission ([#234](https://github.com/pi-rust/rpi-extension/pull/234))

### Other

- *(web)* remove smart session naming from main ([#355](https://github.com/pi-rust/rpi-extension/pull/355))
- refresh bilingual crate READMEs and complete the extension catalog ([#336](https://github.com/pi-rust/rpi-extension/pull/336))
- *(extcore)* limit registry upsert rollback to one entry ([#321](https://github.com/pi-rust/rpi-extension/pull/321))
- *(extcore)* move owned saved history into replay ([#318](https://github.com/pi-rust/rpi-extension/pull/318))
- *(extcore)* reuse transcript filename patterns during timing discovery ([#316](https://github.com/pi-rust/rpi-extension/pull/316))
- *(extcore)* avoid copying validated native history pages ([#312](https://github.com/pi-rust/rpi-extension/pull/312))
- *(extcore)* compute project directory sort keys once ([#303](https://github.com/pi-rust/rpi-extension/pull/303))
- *(extcore)* reuse one run timing index across query selectors ([#297](https://github.com/pi-rust/rpi-extension/pull/297))
- *(extcore)* align partial timing record buffer growth ([#296](https://github.com/pi-rust/rpi-extension/pull/296))
- *(extcore)* cap retained run timing scan memory ([#294](https://github.com/pi-rust/rpi-extension/pull/294))
- *(extcore)* reuse verified native preview support ([#290](https://github.com/pi-rust/rpi-extension/pull/290))
- *(extcore)* skip compaction probes for user-assigned titles ([#282](https://github.com/pi-rust/rpi-extension/pull/282))

## [0.2.21](https://github.com/pi-rust/rpi-extension/compare/rpi-extcore-v0.2.20...rpi-extcore-v0.2.21) - 2026-11-30

### Fixed

- *(extcore)* retry failed turn-end saves on shutdown ([#232](https://github.com/pi-rust/rpi-extension/pull/232))
- *(extcore)* refuse late session publication during shutdown ([#230](https://github.com/pi-rust/rpi-extension/pull/230))
- *(sse)* preserve terminal host state when recovering event gaps ([#227](https://github.com/pi-rust/rpi-extension/pull/227))
- *(extcore)* flush pending turn settlements on shutdown ([#225](https://github.com/pi-rust/rpi-extension/pull/225))
- *(events)* bind transcript cursors to the native host lifetime ([#221](https://github.com/pi-rust/rpi-extension/pull/221))
- *(sse)* end root event streams after native host closure ([#223](https://github.com/pi-rust/rpi-extension/pull/223))
- *(extcore)* retain authoritative turn settlements for registry observers ([#222](https://github.com/pi-rust/rpi-extension/pull/222))
- *(snapshot)* reject a replaced native host ([#220](https://github.com/pi-rust/rpi-extension/pull/220))
- *(events)* avoid resyncing for already replayed events ([#219](https://github.com/pi-rust/rpi-extension/pull/219))
- *(extcore)* keep activity owned by live sessions ([#211](https://github.com/pi-rust/rpi-extension/pull/211))
- *(http)* deliver live events after a stale host cursor ([#210](https://github.com/pi-rust/rpi-extension/pull/210))
- *(extcore)* release settlement watchers on host closure ([#172](https://github.com/pi-rust/rpi-extension/pull/172))
- *(extcore)* release launch lock despite inherited descriptors ([#196](https://github.com/pi-rust/rpi-extension/pull/196))
- *(extcore)* bound projected event replay bytes ([#189](https://github.com/pi-rust/rpi-extension/pull/189))
- *(acp)* scope tool and plan updates to the current run ([#180](https://github.com/pi-rust/rpi-extension/pull/180))

### Other

- *(extcore)* use lightweight session list summaries ([#231](https://github.com/pi-rust/rpi-extension/pull/231))
- *(extcore)* align dependency examples with the published crate ([#229](https://github.com/pi-rust/rpi-extension/pull/229))
- *(snapshot)* move owned native snapshot payloads ([#228](https://github.com/pi-rust/rpi-extension/pull/228))
- *(extcore)* publish fork readback marker atomically ([#173](https://github.com/pi-rust/rpi-extension/pull/173))
- *(mcp)* preserve mixed bridge failure stages ([#212](https://github.com/pi-rust/rpi-extension/pull/212))
- *(extcore)* release the simulated transcript lock explicitly ([#181](https://github.com/pi-rust/rpi-extension/pull/181))

## [0.2.20](https://github.com/pi-rust/rpi-extension/compare/rpi-extcore-v0.2.19...rpi-extcore-v0.2.20) - 2026-11-29

### Fixed

- recheck session activity before idle retirement ([#148](https://github.com/pi-rust/rpi-extension/pull/148))
- retain the native version probe across request cancellation ([#147](https://github.com/pi-rust/rpi-extension/pull/147))
- keep project catalog reads fast and accurate ([#146](https://github.com/pi-rust/rpi-extension/pull/146))
- harden session replay and retirement ([#144](https://github.com/pi-rust/rpi-extension/pull/144))

## [0.2.19](https://github.com/pi-rust/rpi-extension/compare/rpi-extcore-v0.2.18...rpi-extcore-v0.2.19) - 2026-11-28

### Fixed

- *(extcore)* reopen Local Host sessions after abnormal disconnect ([#129](https://github.com/pi-rust/rpi-extension/pull/129))

## [0.2.18](https://github.com/pi-rust/rpi-extension/compare/rpi-extcore-v0.2.17...rpi-extcore-v0.2.18) - 2026-11-27

### Added

- *(web)* share a native Host across Web sessions ([#105](https://github.com/pi-rust/rpi-extension/pull/105))

### Fixed

- *(web)* open local Host sessions in the native default execution mode ([#123](https://github.com/pi-rust/rpi-extension/pull/123))

### Other

- *(release)* prepare workspace-wide SDK 0.31.0 release ([#124](https://github.com/pi-rust/rpi-extension/pull/124))

## [0.2.17](https://github.com/pi-rust/rpi-extension/compare/rpi-extcore-v0.2.16...rpi-extcore-v0.2.17) - 2026-11-25

### Added

- *(web)* fork from assistant message action ([#62](https://github.com/pi-rust/rpi-extension/pull/62))

### Fixed

- *(extcore)* retain native launch ownership through startup cleanup ([#50](https://github.com/pi-rust/rpi-extension/pull/50))

### Fixed

- *(web)* reclaim hosts stuck in `awaiting_input` on an unanswered dialog: after the full idle budget with no requests, the reaper cancels projected dialogs through the normal `ui_dialog_response` path so the plugin settles its tool call and a later pass can close the host. Running operations are never interrupted.

## [0.2.16](https://github.com/pi-rust/rpi-package/compare/rpi-extcore-v0.2.15...rpi-extcore-v0.2.16) - 2026-11-17

### Fixed

- *(web)* regular-weight runtime labels, right-aligned details jump, inline recent chats

## [0.2.15](https://github.com/pi-rust/rpi-package/compare/rpi-extcore-v0.2.14...rpi-extcore-v0.2.15) - 2026-11-13

### Added

- *(web)* read-only resource catalog for global and project scopes, default steer

### Other

- *(web)* account for the read-only resource catalog in the trace mock

## [0.2.14](https://github.com/pi-rust/rpi-package/compare/rpi-extcore-v0.2.13...rpi-extcore-v0.2.14) - 2026-11-10

### Fixed

- *(workspace)* report the browsable root when a folder is missing

### Other

- merge main into dev/web-hmr before PR merge

## [0.2.13](https://github.com/pi-rust/rpi-package/compare/rpi-extcore-v0.2.12...rpi-extcore-v0.2.13) - 2026-11-08

### Other

- Fix native saved-read request and resource tests
- Remove legacy durable runtime from package adapters

## [0.2.12](https://github.com/pi-rust/rpi-package/compare/rpi-extcore-v0.2.11...rpi-extcore-v0.2.12) - 2026-11-07

### Added

- *(web)* release idle session hosts

## [0.2.11](https://github.com/pi-rust/rpi-package/compare/rpi-extcore-v0.2.10...rpi-extcore-v0.2.11) - 2026-11-05

### Added

- *(web)* edit and delete provider configurations
- *(web)* add provider model discovery and connection test
- *(web)* add provider configuration form
- *(web)* add paged history, file previews and execution traces

### Fixed

- *(test)* tolerate Windows process startup jitter
- *(acp)* sync inline image prompt limits
- *(extcore)* gate Windows-only test imports

### Other

- sync dev web branch with main
- Merge remote-tracking branch 'origin/main' into dev/web-hmr
- *(web)* make branding checks portable across clean checkouts

## [0.2.10](https://github.com/pi-rust/rpi-package/compare/rpi-extcore-v0.2.9...rpi-extcore-v0.2.10) - 2026-11-05

### Fixed

- *(extcore)* prove live children with native branch identity

## [0.2.9](https://github.com/pi-rust/rpi-package/compare/rpi-extcore-v0.2.8...rpi-extcore-v0.2.9) - 2026-11-04

### Added

- *(adapters)* expose bounded Code Mode child queries and live feed
- *(extcore)* reconcile bounded child snapshots with native commit replay
- *(extcore)* add capability-gated native ToolProgram child readers

### Fixed

- *(catalog)* reject duplicate headers and page test scans
- *(extcore)* reprove every selected child before live delivery

### Other

- tolerate Windows process cleanup latency

## [0.2.8](https://github.com/pi-rust/rpi-package/compare/rpi-extcore-v0.2.7...rpi-extcore-v0.2.8) - 2026-11-03

### Fixed

- *(web)* retire archived sessions and permanently delete native history ([#183](https://github.com/pi-rust/rpi-package/pull/183))

## [0.2.7](https://github.com/pi-rust/rpi-package/compare/rpi-extcore-v0.2.6...rpi-extcore-v0.2.7) - 2026-11-02

### Added

- *(extcore)* own exact session resource lifecycle and recovery

### Fixed

- *(extcore)* retain resource authority across fork and recovery failures
- *(extcore)* inspect safe legacy package names

### Other

- *(extcore)* synchronize fork capacity admission deterministically

## [0.2.6](https://github.com/pi-rust/rpi-package/compare/rpi-extcore-v0.2.5...rpi-extcore-v0.2.6) - 2026-11-01

### Added

- *(web)* add paged history, file previews and execution traces
- *(acp)* bridge native message IDs, inline images and client file IO
- *(acp)* report native context usage at session and run boundaries
- *(acp)* synchronize live native model and thinking configuration
- *(acp)* discover saved native sessions with bounded pagination
- *(acp)* bridge session-scoped Streamable HTTP MCP tools
- *(acp)* bridge per-session stdio MCP tools through extcore

### Fixed

- *(extcore)* await catalog worker exit before returning page results

### Other

- Merge remote-tracking branch 'origin/main' into feat/web-workspace-history-traces
- *(web)* make branding checks portable across clean checkouts
- *(extcore)* validate raw filename recognition without APFS byte names

## [0.2.5](https://github.com/pi-rust/rpi-package/compare/rpi-extcore-v0.2.4...rpi-extcore-v0.2.5) - 2026-10-31

### Added

- *(acp)* route compact through the shared native run lifecycle

## [0.2.4](https://github.com/pi-rust/rpi-package/compare/rpi-extcore-v0.2.3...rpi-extcore-v0.2.4) - 2026-10-31

### Fixed

- *(acp)* bound active-branch history replay preparation

## [0.2.3](https://github.com/pi-rust/rpi-package/compare/rpi-extcore-v0.2.2...rpi-extcore-v0.2.3) - 2026-10-30

### Added

- *(web)* show authoritative elapsed time for completed runs

### Other

- Merge pull request #119 from pi-rust/fix/web-image-rendering

## [0.2.2](https://github.com/pi-rust/rpi-package/compare/rpi-extcore-v0.2.1...rpi-extcore-v0.2.2) - 2026-10-30

### Fixed

- *(web)* serve project raster image artifacts securely
- *(rpc)* adapt server and shared projections to compact native deltas

### Other

- Merge pull request #116 from pi-rust/fix/rpc-compact-deltas

### Fixed

- Preserve native compact-delta streaming for snapshot-oriented Web consumers through a shared live message projection. Raw native frames stay compact, initial content is retained, late tool identities and complete argument JSON update without guessing, and structural/final snapshots remain authoritative. Text/thinking reconciliation no longer discards nonempty initial content.

## [0.2.1](https://github.com/pi-rust/rpi-package/compare/rpi-extcore-v0.2.0...rpi-extcore-v0.2.1) - 2026-10-29

### Added

- *(acp)* harden protocol lifecycle and capability coverage
- *(durable)* refresh branch state incrementally
- *(web)* add project archiving

### Other

- Merge main into feature-1028 and preserve canonical durable recovery
- Merge remote-tracking branch 'origin/feat/project-archive' into HEAD
- *(durable)* verify branch cursor advances

## [0.2.0](https://github.com/pi-rust/rpi-package/compare/rpi-extcore-v0.1.8...rpi-extcore-v0.2.0) - 2026-10-29

### Other

- *(durable)* [**breaking**] require canonical filtered branch recovery ([#109](https://github.com/pi-rust/rpi-package/pull/109))

### Changed

- Query native branches once with a non-empty `customTypes` array and require `filtered: true`; remove full-branch/singular APIs, per-type merging and old-host fallback.
- Project only canonical durable journals and propagate advertised-capability query/replay failures instead of silently disabling durable state. Sessions without durable capabilities remain supported; HTTP, ACP and Web wire contracts are unchanged.

## [0.1.8](https://github.com/pi-rust/rpi-package/compare/rpi-extcore-v0.1.7...rpi-extcore-v0.1.8) - 2026-10-28

### Fixed

- *(durable)* replay journal deltas and legacy bases

### Other

- test durable legacy read compatibility
- preserve legacy durable reads during refresh
- mark legacy durable reads for removal
- Revert "remove legacy durable entry discriminator"
- remove legacy durable entry discriminator
- simplify durable replay to canonical branch reads

## [0.1.7](https://github.com/pi-rust/rpi-package/compare/rpi-extcore-v0.1.6...rpi-extcore-v0.1.7) - 2026-10-28

### Other

- Merge pull request #99 from pi-rust/feature-1028
- *(durable)* remove background polling

## [0.1.6](https://github.com/pi-rust/rpi-package/compare/rpi-extcore-v0.1.5...rpi-extcore-v0.1.6) - 2026-10-28

### Other

- *(transcript)* reduce session snapshot and branch polling cost

## [0.1.5](https://github.com/pi-rust/rpi-package/compare/rpi-extcore-v0.1.4...rpi-extcore-v0.1.5) - 2026-10-28

### Added

- consolidate durable state and publish commit updates ([#91](https://github.com/pi-rust/rpi-package/pull/91))

## [0.1.4](https://github.com/pi-rust/rpi-package/compare/rpi-extcore-v0.1.3...rpi-extcore-v0.1.4) - 2026-10-26

### Added

- *(web)* refine workspace composer and tool output

## [0.1.3](https://github.com/pi-rust/rpi-package/compare/rpi-extcore-v0.1.2...rpi-extcore-v0.1.3) - 2026-10-25

### Added

- *(durable)* add branch-backed durable runtime

### Fixed

- *(extcore)* keep test helpers out of published builds
- *(durable)* require advertised branch capabilities

### Added

- Connect `DurableCoordinator` to `Service` session lifecycles, native branch
  recovery, lifecycle event observation and atomic custom-entry persistence.
- Add native RPC support for reading the selected session branch and appending
  protocol-neutral custom entries.
- Add protocol-neutral durable control-plane mutations for run recovery and
  branch-scoped queue operations.
  observation, mutation persistence and append-failure rollback.
- Publish bounded revision-based durable changes for reconnectable adapters.
- Detect optional durable branch support from the native ready capability list
  before probing branch RPCs; hosts without an explicit capability list safely
  remain ordinary non-durable sessions.

## [0.1.2](https://github.com/pi-rust/rpi-package/compare/rpi-extcore-v0.1.1...rpi-extcore-v0.1.2) - 2026-10-25

### Added

- Add the protocol-neutral `durable` coordinator for bounded run, tool
  recovery and branch-scoped work queue semantics.
- Prepare the crate for independent crates.io consumption with explicit package
  metadata, docs.rs configuration and public API guidance.

## [0.1.1](https://github.com/pi-rust/rpi-package/compare/rpi-extcore-v0.1.0...rpi-extcore-v0.1.1) - 2026-10-25

### Other

- *(snapshot)* parallelize messages and history requests

## [0.1.0](https://github.com/pi-rust/rpi-package/releases/tag/rpi-extcore-v0.1.0) - 2026-10-24

### Fixed

- *(web)* improve session loading and workspace UI
- resolve HTTP paths and finalize host sessions reliably

### Other

- extract shared extension core and HTTP adapter
