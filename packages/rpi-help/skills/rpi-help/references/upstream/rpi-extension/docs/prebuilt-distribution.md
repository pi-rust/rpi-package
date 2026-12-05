# Prebuilt extension distribution protocol v1

This protocol maps an extension's Cargo package name and **package version** to
its prebuilt native library. A repository may publish many extensions with
independent versions; the workspace version and latest repository Release are
not substitutes for the requested package version.

## Release workflow

Publishing runs **Version and publish crates** (`release-cargo.yml`) by manual
dispatch on `main`, with the `mode` input defaulting to `dry-run`. release-plz
compares the workspace with the published crates.io baseline, bumps versions for
unpublished changes, regenerates changelogs and synchronizes
`catalog/packages.json`; the workflow then tests the workspace, dry-runs
`cargo publish --workspace`, merges the prepared metadata through a version pull
request and publishes the crates with per-package `<package>-v<version>` tags
and GitHub Releases. Publish mode needs the `CARGO_REGISTRY_TOKEN` secret.
`dry-run` validates the candidate metadata, workspace tests and crate packages
in the runner checkout. Version PRs, release tags, uploads, and the
cross-platform asset jobs require `publish`. Versions already on crates.io are
skipped.

Prebuilt assets are built from the exact release commit for Windows x64, Linux
GNU x64/ARM64, Linux x64 musl and macOS Intel/Apple Silicon. Each package
Release receives individual extension archives and an `rpi-extension.json`
manifest with download URLs, SHA-256 hashes, target triples, library names and
SDK ABI; `release-assets.yml` also produces the full bundle and standalone
bridges.

**Publish GitHub extensions** (`release-github.yml`) is the GitHub-only backfill
entry: it needs no crates.io token, prepares immutable tags and drafts for
already versioned packages, and publishes drafts only after every supported
platform succeeds. Do not run it for versions that the crates.io flow is
releasing in the same batch. See [the GitHub release guide](github-releases.md)
for that path, retries, optional credentials and Android requirements.

For a manual **Build portable Web releases** (`release-web.yml`) run, create a
GitHub Release for the existing `rpi-web-vX.Y.Z` or `rpi-web-vX.Y.Z-preview` tag
before dispatch. Use the exact commit SHA referenced by the tag. Mark a preview
as a prerelease. If upload failed after the platform builds completed, fix the
release and rerun the failed jobs to reuse the original build artifacts.

Host developers can implement prebuilt installation using the discovery
protocol below and its [JSON schema](rpi-extension.schema.json). Use
`--github pi-rust/rpi-extension` when metadata still points at the upstream
repository, and pin `--version` for a known release. Packages have independent
versions.

## Discovery

1. Resolve the package and requested version through crates.io. With no version
   specified, select the latest non-yanked stable version. Use the package's
   `repository` metadata to locate the GitHub repository; do not infer an owner
   from the package name. The official package catalog also includes
   `repository` and `prebuilt_manifest` for each recorded version.
   For example, `GET https://crates.io/api/v1/crates/rpi-goal` exposes
   `crate.repository` as `https://github.com/pi-rust/rpi-package` and provides
   versions in `versions[].num` with their `yanked` flags.
2. For a repository at `https://github.com/<owner>/<repo>`, request:

   ```text
   https://github.com/<owner>/<repo>/releases/download/<package>-v<version>/rpi-extension.json
   ```

3. Require `schema_version == 1` and check that `name`, `version`, `repository`
   and `tag` match the resolved package. Match an exact Rust target triple from
   `targets`, including the libc/ABI variant. GNU Linux archives cannot be
   substituted for musl, Windows MSVC for GNU, or x86_64 for aarch64.
4. Check the recorded plugin ABI against the host's supported ABI. `sdk.version`
   is the actual SDK dependency compiled into the library, not the manifest's
   minimum version requirement. The host's existing entrypoint validation must
   also check ABI and API struct size when loading the extension.
5. Download the selected archive, check its byte length and SHA-256, and
   extract only the declared library. Check the extracted library's SHA-256,
   then install it using the host's normal transactional extension installer.

The distribution is source-agnostic once discovered: multiple packages can
resolve to the same repository, and third-party repositories can implement the
same protocol. A host may provide an explicit repository override or trusted
registry mapping for extensions that have not been published to crates.io.

Each extension crate owns its prebuilt support declaration in `Cargo.toml`:

```toml
[package.metadata.rpi.prebuilt]
supported-targets = [
  "x86_64-pc-windows-msvc",
  "x86_64-unknown-linux-gnu",
  "aarch64-unknown-linux-gnu",
  "x86_64-unknown-linux-musl",
  "x86_64-apple-darwin",
  "aarch64-apple-darwin",
]
```

The default for a missing declaration is the five historical GNU/Windows/macOS
targets; it never opts a crate into musl. Release CI reads this metadata from
the exact source checkout, builds only declared target/package combinations,
and validates each package manifest against the same declaration. A crate such
as `rpi-voice` can therefore remain GNU-only without blocking musl artifacts
for other crates.

`rpi-extension.json` is uploaded **after all platform archives are available**.
A missing manifest means the requested version has no complete prebuilt release
yet. Report that state or retry later; never silently install another package's
latest bundle, downgrade the version, or compile source without the user's
selected fallback policy. Checksums provide download integrity; the repository
selected during discovery remains the publisher trust boundary.

## Package Release layout

Example for `rpi-goal` version `0.1.7` in this repository:

```text
Release tag: rpi-goal-v0.1.7
  rpi-extension.json
  rpi-goal-0.1.7-x86_64-pc-windows-msvc.zip
  rpi-goal-0.1.7-x86_64-unknown-linux-gnu.tar.gz
  rpi-goal-0.1.7-aarch64-unknown-linux-gnu.tar.gz
  rpi-goal-0.1.7-x86_64-unknown-linux-musl.tar.gz
  rpi-goal-0.1.7-x86_64-apple-darwin.tar.gz
  rpi-goal-0.1.7-aarch64-apple-darwin.tar.gz
```

Each package archive is flat and contains only that extension's library. Cargo
library target names determine file names, including `lib` on Unix; consumers
must read `library.path` rather than derive it from the package name.

Example manifest showing one target (each package lists only its declared supported targets):

```json
{
  "schema_version": 1,
  "name": "rpi-goal",
  "version": "0.1.7",
  "repository": "https://github.com/pi-rust/rpi-package",
  "tag": "rpi-goal-v0.1.7",
  "source_commit": "0123456789abcdef0123456789abcdef01234567",
  "sdk": { "version": "0.3.20", "plugin_abi": 4 },
  "targets": {
    "x86_64-pc-windows-msvc": {
      "url": "https://github.com/pi-rust/rpi-package/releases/download/rpi-goal-v0.1.7/rpi-goal-0.1.7-x86_64-pc-windows-msvc.zip",
      "format": "zip",
      "size": 123456,
      "sha256": "<64 lowercase hexadecimal characters>",
      "library": {
        "path": "rpi_goal.dll",
        "sha256": "<64 lowercase hexadecimal characters>"
      }
    }
  }
}
```

The machine-readable contract is [rpi-extension.schema.json](rpi-extension.schema.json).
Unknown fields may be ignored; unknown schema versions must be rejected.

## Bundles and build provenance

The aggregate Release `rpi-packages-<first 12 characters of source commit>`
contains `rpi-packages.json`, five full GNU platform bundles, and five
standalone ACP bridge archives. Individual package Releases may additionally
contain musl archives when that crate declares musl support. Bundles contain
all workspace cdylibs for their GNU targets, the installer, and
the catalog. `rpi-packages.json` maps target triples to archive checksums and
the individual package versions, SDK identities and library checksums.
It is a convenience distribution for installing the whole collection; single
package installation uses the package Release above.

All GNU builds use the same exact Git commit. Linux GNU builds use Ubuntu
22.04. The x86_64 musl job uses a native musl toolchain container and builds
only crates that explicitly declare `x86_64-unknown-linux-musl` support in
`[package.metadata.rpi.prebuilt].supported-targets`. All workspace extension
crates except `rpi-voice` declare x86_64 musl support.
`rpi-voice` remains GNU-only because of its ALSA, native-tls/OpenSSL and
sherpa-onnx native dependencies. A native Alpine Rust toolchain builds the
complete selected package list; each library must exist and pass ELF dependency,
export, and musl `dlopen` checks before it can be packaged. Windows ARM64,
Linux aarch64 musl and 32-bit platforms are
not currently built. The loader performs the final host compatibility check.

Musl builds use `-C target-feature=-crt-static` because Rust otherwise drops
`cdylib` targets for the musl target. Individual package manifests are the
source of truth; a missing declaration never opts a crate into musl. Do not
mix GNU and musl plugins or hosts: the libc variant is part of the exact target
triple and the archive slug.

## Release automation

When manually dispatched on `main`, the release workflow prepares versions and
changelogs, synchronizes the catalog, runs tests and Cargo publishing preflight,
and opens and squash-merges a PR containing the tested release metadata. It never pushes
directly to protected `main`. The repository must allow Actions to create PRs.
Because the required `require-issue` context only starts after the PR exists, the
workflow waits up to 20 minutes for that check to report success before merging
(`RELEASE_REQUIRED_CHECK` and `RELEASE_CHECK_TIMEOUT_SECONDS` override the
context and the bound). A failing or timed-out check ends the run and leaves
the version PR open. The workflow checks `main` again after the required check
passes. If `main` advanced while waiting, rerun the release on the new commit
to regenerate and validate the version metadata.
If approval or additional required checks are added later, merge that PR
through the normal review flow
and rerun the release workflow on `main`. The comparison checkout uses the newest
stable `rpi-web-v*` tag reachable from the current commit and no newer than the
manifest version. A merged but unpublished version therefore compares against
its previous release; retries do not require creating or moving a version tag.

The workflow then publishes crates, creates per-package tags/Releases, and
calls the cross-platform build workflow directly. This direct call is needed
because pushes/releases made with `GITHUB_TOKEN` do not trigger another
workflow automatically (see [GitHub's token event behavior](https://docs.github.com/en/actions/concepts/security/github_token)).
For unattended version PRs, set `RELEASE_GITHUB_TOKEN` to a repository-scoped
fine-grained personal access token with Pull requests write permission, or a
GitHub App installation token supplied at execution time. The built-in
`GITHUB_TOKEN` can create the PR when repository settings allow it, but does
not trigger the `pull_request_target` workflow that supplies `require-issue`.
With the built-in token, a maintainer must update the reviewed version PR to
trigger the check before the workflow's wait expires. Both paths use the same
protected merge.

To resume a partial Cargo release after `main` has advanced, dispatch
`release-cargo.yml` on `main` with `mode=publish` and `source_ref` set to the
full SHA of the original release commit. The retry validates that commit and
publishes its remaining crates using the existing versions and tags. Platform
assets are selected from tags pointing to that commit.

The build pipeline preserves Actions artifacts for 14 days. GNU bundle
assembly and per-package target matrices verify source commit, package
identity, SDK identity and checksums before uploading discovery manifests. The
musl build also uses a native musl `dlopen`/`dlsym` smoke loader against
`rpi-goal` before packaging. A completed manifest and its archives are
preserved on retry; unfinished releases can finish uploading safely.
To recover a failed asset build, rerun the failed jobs or manually invoke
`release-assets.yml` with the published commit and a JSON array of its package
tags. The existing `release-unix.yml` entry point now manually builds the
GNU platform bundles from its supplied tag; individual musl package assets are
built according to each crate's target declaration.

Repository prerequisites: `CARGO_REGISTRY_TOKEN` with publishing permission
for all extension crates, the version PR setup above, and permission for the workflow token to push its release branch and create
Releases. `main` remains protected against direct pushes, including bot pushes.

## Optional RustFS/CDN mirror

GitHub Releases remain the canonical package source. The asset workflow can
also copy the exact validated archives and discovery manifests to an optional
S3-compatible RustFS bucket. Configure these repository Actions secrets to
enable it:

```text
RPI_RUSTFS_ENDPOINT
RPI_RUSTFS_BUCKET
RPI_RUSTFS_ACCESS_KEY
RPI_RUSTFS_SECRET_KEY
RPI_CDN_BASE_URL=https://assets.bigfisharc.cn
```

Objects use the shared public layout:

```text
rpi-package/releases/<package-tag>/rpi-extension.json
rpi-package/releases/<package-tag>/<archive>
rpi-package/releases/<bundle-tag>/rpi-packages.json
rpi-package/releases/<bundle-tag>/<archive>
rpi-package/releases/<web-tag>/rpi-web-release.json
rpi-package/releases/<web-tag>/<archive>
```

The workflow reads each discovery manifest from its GitHub Release. It reuses a
local archive only when the size and SHA-256 match the published manifest, and
otherwise downloads and verifies the attached release asset. The workflow copies
the original manifest after its archives. Rerunning a release can therefore fill
in missing CDN objects even when the rebuilt archives differ.

Automatic mirroring is skipped when no RustFS settings are present. A partial
configuration fails the mirror. The uploader retries transient errors and
checks the destination again before each attempt. It verifies the size and
SHA-256 of existing objects and uses conditional writes for missing objects.
Configure the RustFS bucket/CDN for public object reads without public listing,
writing or deleting. Use a short cache for manifests and long immutable caching
for versioned archives. The client trusts the GitHub manifest and uses the CDN
as an optional archive accelerator.

A configured mirror failure appears as a failed asset job for the bundle and
Web workflows. The independent extension workflow can still finalize its GitHub
Release when its optional mirror reports a warning. To repair a mirror without
rebuilding or re-publishing, dispatch `release-cdn.yml` on `main` with the full
`source_ref` shared by the releases. Pass `package_releases` as a JSON array of
package tags, `bundle_tag` for a bundle or `web_tag` to copy both Web manifests
and their archives. Select at least one release. The repair workflow fails if
RustFS is unconfigured or a selected object cannot be verified or uploaded.
