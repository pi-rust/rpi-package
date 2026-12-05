# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.30](https://github.com/pi-rust/rpi-extension/compare/rpi-httpcore-v0.1.29...rpi-httpcore-v0.1.30) - 2026-12-04

### Added

- *(web)* related-files tab — session file tool records in the project panel ([#345](https://github.com/pi-rust/rpi-extension/pull/345))
- *(web)* smart session naming in Settings, on by default, with a naming-model picker ([#340](https://github.com/pi-rust/rpi-extension/pull/340))
- *(web)* add platform guidance and verified file presentation ([#330](https://github.com/pi-rust/rpi-extension/pull/330))
- *(web)* smart session naming at prompt, compact and fork anchors ([#169](https://github.com/pi-rust/rpi-extension/pull/169))

### Fixed

- *(events)* share retained SSE replay payloads ([#174](https://github.com/pi-rust/rpi-extension/pull/174))
- *(httpcore)* encode attachment names for project downloads ([#305](https://github.com/pi-rust/rpi-extension/pull/305))
- *(extcore)* preserve whitespace in Git status paths ([#304](https://github.com/pi-rust/rpi-extension/pull/304))
- *(extcore)* require a child directory for catalog-only projects ([#302](https://github.com/pi-rust/rpi-extension/pull/302))
- *(extcore)* restore metadata for explicitly configured projects ([#299](https://github.com/pi-rust/rpi-extension/pull/299))
- *(httpcore)* keep event authorization and revocation live together ([#259](https://github.com/pi-rust/rpi-extension/pull/259))
- *(httpcore)* separate upload payload and multipart limits ([#247](https://github.com/pi-rust/rpi-extension/pull/247))
- *(httpcore)* bound request-header reads and close unused sockets on stop ([#246](https://github.com/pi-rust/rpi-extension/pull/246))
- *(httpcore)* keep shutting down when status output is closed ([#244](https://github.com/pi-rust/rpi-extension/pull/244))
- *(httpcore)* join connections at the HTTP shutdown deadline ([#242](https://github.com/pi-rust/rpi-extension/pull/242))
- *(httpcore)* reject invalid admission before listener startup ([#239](https://github.com/pi-rust/rpi-extension/pull/239))
- *(httpcore)* honor stop while preparing the native backend ([#238](https://github.com/pi-rust/rpi-extension/pull/238))
- *(httpcore)* retain native cleanup past HTTP drain deadline ([#233](https://github.com/pi-rust/rpi-extension/pull/233))

### Other

- *(web)* remove smart session naming from main ([#355](https://github.com/pi-rust/rpi-extension/pull/355))
- refresh bilingual crate READMEs and complete the extension catalog ([#336](https://github.com/pi-rust/rpi-extension/pull/336))
- *(extcore)* reuse one run timing index across query selectors ([#297](https://github.com/pi-rust/rpi-extension/pull/297))
- *(httpcore)* describe environment and authorization precedence ([#235](https://github.com/pi-rust/rpi-extension/pull/235))

## [0.1.29](https://github.com/pi-rust/rpi-extension/compare/rpi-httpcore-v0.1.28...rpi-httpcore-v0.1.29) - 2026-11-30

### Fixed

- *(sse)* preserve terminal host state when recovering event gaps ([#227](https://github.com/pi-rust/rpi-extension/pull/227))
- *(events)* bind transcript cursors to the native host lifetime ([#221](https://github.com/pi-rust/rpi-extension/pull/221))
- *(sse)* end root event streams after native host closure ([#223](https://github.com/pi-rust/rpi-extension/pull/223))
- *(snapshot)* reject a replaced native host ([#220](https://github.com/pi-rust/rpi-extension/pull/220))
- *(events)* avoid resyncing for already replayed events ([#219](https://github.com/pi-rust/rpi-extension/pull/219))
- *(http)* deliver live events after a stale host cursor ([#210](https://github.com/pi-rust/rpi-extension/pull/210))

## [0.1.28](https://github.com/pi-rust/rpi-extension/compare/rpi-httpcore-v0.1.27...rpi-httpcore-v0.1.28) - 2026-11-29

### Fixed

- retain the native version probe across request cancellation ([#147](https://github.com/pi-rust/rpi-extension/pull/147))
- keep project catalog reads fast and accurate ([#146](https://github.com/pi-rust/rpi-extension/pull/146))
- harden session replay and retirement ([#144](https://github.com/pi-rust/rpi-extension/pull/144))

## [0.1.27](https://github.com/pi-rust/rpi-extension/compare/rpi-httpcore-v0.1.26...rpi-httpcore-v0.1.27) - 2026-11-28

### Other

- updated the following local packages: rpi-extcore

## [0.1.26](https://github.com/pi-rust/rpi-extension/compare/rpi-httpcore-v0.1.25...rpi-httpcore-v0.1.26) - 2026-11-27

### Added

- *(web)* share a native Host across Web sessions ([#105](https://github.com/pi-rust/rpi-extension/pull/105))

### Other

- *(release)* prepare workspace-wide SDK 0.31.0 release ([#124](https://github.com/pi-rust/rpi-extension/pull/124))

### Fixed

- *(web)* add a bounded batch session metadata endpoint for multi-session archive

## [0.1.25](https://github.com/pi-rust/rpi-extension/compare/rpi-httpcore-v0.1.24...rpi-httpcore-v0.1.25) - 2026-11-23

### Fixed

- *(webfetch)* reject bracketed IPv6 literals and add security probes ([#52](https://github.com/pi-rust/rpi-extension/pull/52))

## [0.1.24](https://github.com/pi-rust/rpi-package/compare/rpi-httpcore-v0.1.23...rpi-httpcore-v0.1.24) - 2026-11-17

### Other

- updated the following local packages: rpi-extcore

## [0.1.23](https://github.com/pi-rust/rpi-package/compare/rpi-httpcore-v0.1.22...rpi-httpcore-v0.1.23) - 2026-11-13

### Added

- *(web)* read-only resource catalog for global and project scopes, default steer

### Fixed

- *(web)* keep the selected session alive for the advertised idle timeout

### Other

- *(web)* account for the read-only resource catalog in the trace mock

## [0.1.22](https://github.com/pi-rust/rpi-package/compare/rpi-httpcore-v0.1.21...rpi-httpcore-v0.1.22) - 2026-11-10

### Other

- merge main into dev/web-hmr before PR merge

## [0.1.21](https://github.com/pi-rust/rpi-package/compare/rpi-httpcore-v0.1.20...rpi-httpcore-v0.1.21) - 2026-11-10

### Added

- *(node)* add protocol-neutral node host core ([#249](https://github.com/pi-rust/rpi-package/pull/249))

### Changed

- Renamed this crate from `rpi-http` to `rpi-httpcore`. The HTTP/SSE API, `/api/v1` routes, SSE contract, authentication/Host checks and the API-only executable behavior are unchanged; the binary is now `rpi-httpcore`. The `rpi-http` crate name now belongs to the native plugin entry point (0.2.0).

## [0.1.20](https://github.com/pi-rust/rpi-package/compare/rpi-http-v0.1.19...rpi-http-v0.1.20) - 2026-11-07

### Added

- *(web)* release idle session hosts

## [0.1.19](https://github.com/pi-rust/rpi-package/compare/rpi-http-v0.1.18...rpi-http-v0.1.19) - 2026-11-05

### Other

- updated the following local packages: rpi-extcore

## [0.1.18](https://github.com/pi-rust/rpi-package/compare/rpi-http-v0.1.17...rpi-http-v0.1.18) - 2026-11-05

### Other

- updated the following local packages: rpi-extcore

## [0.1.17](https://github.com/pi-rust/rpi-package/compare/rpi-http-v0.1.16...rpi-http-v0.1.17) - 2026-11-04

### Added

- *(adapters)* expose bounded Code Mode child queries and live feed

## [0.1.16](https://github.com/pi-rust/rpi-package/compare/rpi-http-v0.1.15...rpi-http-v0.1.16) - 2026-11-03

### Fixed

- *(web)* retire archived sessions and permanently delete native history ([#183](https://github.com/pi-rust/rpi-package/pull/183))

## [0.1.15](https://github.com/pi-rust/rpi-package/compare/rpi-http-v0.1.14...rpi-http-v0.1.15) - 2026-11-02

### Other

- updated the following local packages: rpi-extcore

## [0.1.14](https://github.com/pi-rust/rpi-package/compare/rpi-http-v0.1.13...rpi-http-v0.1.14) - 2026-11-01

### Added

- *(web)* add paged history, file previews and execution traces

### Other

- *(web)* make branding checks portable across clean checkouts

## [0.1.13](https://github.com/pi-rust/rpi-package/compare/rpi-http-v0.1.12...rpi-http-v0.1.13) - 2026-10-31

### Other

- updated the following local packages: rpi-extcore

## [0.1.12](https://github.com/pi-rust/rpi-package/compare/rpi-http-v0.1.11...rpi-http-v0.1.12) - 2026-10-31

### Other

- updated the following local packages: rpi-extcore

## [0.1.11](https://github.com/pi-rust/rpi-package/compare/rpi-http-v0.1.10...rpi-http-v0.1.11) - 2026-10-30

### Added

- *(web)* show authoritative elapsed time for completed runs

### Other

- Merge pull request #119 from pi-rust/fix/web-image-rendering

## [0.1.10](https://github.com/pi-rust/rpi-package/compare/rpi-http-v0.1.9...rpi-http-v0.1.10) - 2026-10-30

### Fixed

- *(web)* serve project raster image artifacts securely

## [0.1.8](https://github.com/pi-rust/rpi-package/compare/rpi-http-v0.1.7...rpi-http-v0.1.8) - 2026-10-29

### Other

- updated the following local packages: rpi-extcore

## [0.1.7](https://github.com/pi-rust/rpi-package/compare/rpi-http-v0.1.6...rpi-http-v0.1.7) - 2026-10-28

### Other

- updated the following local packages: rpi-extcore

## [0.1.6](https://github.com/pi-rust/rpi-package/compare/rpi-http-v0.1.5...rpi-http-v0.1.6) - 2026-10-28

### Other

- updated the following local packages: rpi-extcore

## [0.1.5](https://github.com/pi-rust/rpi-package/compare/rpi-http-v0.1.4...rpi-http-v0.1.5) - 2026-10-28

### Other

- updated the following local packages: rpi-extcore

## [0.1.3](https://github.com/pi-rust/rpi-package/compare/rpi-http-v0.1.2...rpi-http-v0.1.3) - 2026-10-26

### Added

- *(web)* refine workspace composer and tool output

## [0.1.1](https://github.com/pi-rust/rpi-package/compare/rpi-http-v0.1.0...rpi-http-v0.1.1) - 2026-10-25

### Other

- updated the following local packages: rpi-extcore

## [0.1.0](https://github.com/pi-rust/rpi-package/releases/tag/rpi-http-v0.1.0) - 2026-10-24

### Fixed

- *(web)* improve session loading and workspace UI
- resolve HTTP paths and finalize host sessions reliably

### Other

- extract shared extension core and HTTP adapter
