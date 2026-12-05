---
name: rpi-extension-packaging
description: >
  Prepare a Rust cdylib for rpi installation and catalog discovery. Add the
  repository metadata, generate a valid prebuilt Release manifest from the
  built artifacts, and verify cross-platform CI, host loading and installation.
license: MIT
metadata:
  target: rpi-extension
  schema: v1
  reference_repo: https://github.com/pi-rust/rpi-extension
---

# 把仓库变成可安装、可收录的 rpi 扩展

先检查仓库的 `Cargo.toml`、锁定的 `rpi-plugin-sdk` 版本、现有 CI 和目标平台。以下流程适用于 Rust 原生扩展（`[lib] crate-type` 包含 `cdylib`）。如果项目是独立 skill 或集合包，按对应格式处理。

预编译发布优先。只有源码时，可用 `rpi install --path .` 从本地检出的扩展 crate 构建。已有 `Cargo.lock` 时可加 `--locked`。已发布到 crates.io 的扩展也可用 `rpi install PACKAGE --build`。`--github` 用于预编译安装，不能与 `--build` 或 `--path` 同用。

## 1. 目录发现读取仓库根目录

在公开 GitHub 仓库的**默认分支**根目录放 `rpi-extension.json`，仓库 Topics 加 `rpi-extension`。新提交的扩展必须在收录元数据中填写中英文简介。可信仓库用 `catalog/packages.json` 提交多个条目时，每个条目使用相同的双语字段。

```json
{
  "name": "rpi-acp",
  "description": "通过 ACP 将 rpi 接入 Zed 等编辑器，支持流式回复、持久化会话、恢复与取消。",
  "descriptionEn": "Use rpi in Zed and other ACP clients, with streamed replies, persistent sessions, restore and cancellation.",
  "version": "0.2.19",
  "type": "extension",
  "license": "MIT",
  "targets": ["x86_64-pc-windows-msvc"]
}
```

- `name` 是与 Cargo 包及 Release tag 一致的稳定安装标识，也是英文界面的默认显示名。
- `description` 和 `descriptionEn` 分别填写准确的中文和英文简介，两者都必须是去掉首尾空白后非空的 JSON 字符串，键名严格区分大小写。交付前逐项检查语言、内容和拼写。
- 已发布的 `descriptionZh` 继续作为中文简介，存在时优先采用。
- `nameEn` 可选，用于覆盖英文界面显示名；不填时目录显示 `name`。`nameZh` 不需要填写。
- `version` 填与 Release 一致的精确语义版本，`type` 推荐显式写 `extension`，`license` 可省略。目录会同步作者更新的双语文案，后台手工编辑的字段保留原值。
- 根目录的 `targets` 可省略。目录从经过校验的 Release 安装清单读取实际发布的平台。
- 目录根据包名和仓库生成安装命令，不带版本，默认安装最新稳定 Release。社区预编译命令形如 `rpi install PACKAGE --github OWNER/REPO`。上架前，目录会校验收录清单 `version` 对应 Release 的清单和归档资产，因此请让该版本与最新稳定 Release 保持一致。
- 只发布源码时，收录清单加 `"build": "source"`，并在默认分支根目录提供包名和版本一致的 `cdylib` crate。目录优先使用同版本的合格预编译 Release，源码安装会检出已检查的 Git 提交并执行 `rpi install --path`。在干净的检出目录验证这条命令。
- topic 用于 GitHub 发现。社区仓库进入审核队列，自动上架和官方标记由目录的可信仓库名单控制。

## 2. 安装器读取 GitHub Release 资产

每个包按 `<name>-v<version>` 发布独立 Release。把按平台打好的压缩包上传到该 Release，再上传同一 Release 的 `rpi-extension.json`。安装器读取的路径如下。

```text
https://github.com/<owner>/<repo>/releases/download/<name>-v<version>/rpi-extension.json
```

以下是 `rpi-acp-v0.2.19` 实际发布清单中的一个目标。生成自己的清单时，按实际构建填入所有支持的目标。

```json
{
  "schema_version": 1,
  "name": "rpi-acp",
  "version": "0.2.19",
  "repository": "https://github.com/pi-rust/rpi-extension",
  "tag": "rpi-acp-v0.2.19",
  "source_commit": "8494eceb29025d724b4a3b9320efb5eecd9fec82",
  "sdk": {
    "version": "0.3.20",
    "plugin_abi": 4
  },
  "targets": {
    "x86_64-pc-windows-msvc": {
      "url": "https://github.com/pi-rust/rpi-extension/releases/download/rpi-acp-v0.2.19/rpi-acp-0.2.19-x86_64-pc-windows-msvc.zip",
      "format": "zip",
      "size": 4196769,
      "sha256": "5710a6a6070b80feb2cfc1e9d9e304342a85e8ec8196d2cf04899fd3fb74cfd7",
      "library": {
        "path": "rpi_acp.dll",
        "sha256": "bc1e8425438b50d8c47b3ac8e853b50565d40d3480a89ac0d305d85955daf98c"
      }
    }
  }
}
```

- 示例中的顶层字段均必填。协议版本字段 `schema_version` 固定为 `1`，`version` 填包版本。英文显示名称及中英文简介填在目录收录元数据中。
- `repository`、`name`、`version`、`tag` 必须匹配请求的包与 Release。`source_commit` 填构建实际使用的 40 位小写 Git 提交 SHA。`sdk.version` 与 `sdk.plugin_abi` 取实际构建使用的 SDK，ABI 需与目标宿主相容。
- `targets` 是以精确目标三元组为键的对象。Linux GNU 与 musl 分开声明。每条记录必须有同仓库同 tag 的资产 `url`、`format`（`zip` 或 `tar.gz`）、归档字节数 `size`、归档 `sha256`，以及库文件的 `library.path` 和 `library.sha256`。
- 每份归档只打包当前扩展的动态库，库文件放在归档根目录。`library.path` 填真实文件名，后缀按平台使用 `.so`、`.dylib` 或 `.dll`。两个 SHA-256 均为 64 位小写十六进制，分别对最终上传的归档与归档内的库文件计算。

用官方 [JSON Schema](https://github.com/pi-rust/rpi-extension/blob/main/docs/rpi-extension.schema.json) 校验发布清单，再按 [预编译发布协议](https://github.com/pi-rust/rpi-extension/blob/main/docs/prebuilt-distribution.md) 核对 tag、目标、资产和兼容性。

## 3. 给仓库接上 CI

### 基础检查

参考官方 [`office-checks.yml`](https://github.com/pi-rust/rpi-extension/blob/main/.github/workflows/office-checks.yml) 或 [`server-checks.yml`](https://github.com/pi-rust/rpi-extension/blob/main/.github/workflows/server-checks.yml)，按扩展支持的平台与依赖改动矩阵和路径。将下方的 `PACKAGE` 换成 Cargo 包名。

```yaml
name: Extension checks
on:
  pull_request:
  push:
    branches: [main]
permissions:
  contents: read
jobs:
  checks:
    strategy:
      fail-fast: false
      matrix:
        os: [ubuntu-latest, macos-latest, windows-latest]
    runs-on: ${{ matrix.os }}
    timeout-minutes: 30
    steps:
      - uses: actions/checkout@v4
        with:
          persist-credentials: false
      - uses: dtolnay/rust-toolchain@stable
        with:
          components: rustfmt, clippy
      - uses: Swatinem/rust-cache@v2
      - run: cargo fmt --check -p PACKAGE
      - run: cargo test --locked -p PACKAGE
      - run: cargo clippy --locked -p PACKAGE --all-targets --no-deps -- -D warnings
```

### 宿主冒烟

在 PR 上执行 `cargo build --release --locked -p PACKAGE`。把刚生成的动态库单独放入测试目录，用兼容的 rpi 插件加载器实际加载，断言扩展或其工具、命令成功注册。可参考官方 `Taskfile.yml` 的 `smoke` 任务与 [`tools/rpi-package-smoke`](https://github.com/pi-rust/rpi-extension/tree/main/tools/rpi-package-smoke)。有现成的宿主夹具时，可用 `rpi --extensions-dir PATH` 指向该目录，再用对应夹具断言注册结果。PR 冒烟使用当前 checkout 的产物，`rpi install PACKAGE --github OWNER/REPO` 留给发布后的安装测试。PR 工作流使用只读权限和超时设置。

### 发布

- 参考官方 [`release-assets.yml`](https://github.com/pi-rust/rpi-extension/blob/main/.github/workflows/release-assets.yml) 的平台构建和上传顺序。纯 GitHub 发布参考 [`release-github.yml`](https://github.com/pi-rust/rpi-extension/blob/main/.github/workflows/release-github.yml)，同时发 crates.io 时参考 [`release-cargo.yml`](https://github.com/pi-rust/rpi-extension/blob/main/.github/workflows/release-cargo.yml)。把官方仓库专用的工作区路径、脚本与制品矩阵改成当前项目的配置。
- 从同一个版本 tag 的 commit 构建所有承诺支持的目标。按平台安装系统依赖。Linux musl 扩展参考 [`musl-checks.yml`](https://github.com/pi-rust/rpi-extension/blob/main/.github/workflows/musl-checks.yml)，使用对应工具链并检查动态链接与加载。
- CI 根据产物生成 Release 清单，校验打包与哈希。先上传所有目标的归档，再上传清单，最后公开 Release。只在发布工作流授予上传资产所需的写权限。

## 4. 发布自检

替换 `OWNER/REPO`、`PACKAGE`、`VERSION`、`TAG` 为实际值，`TAG` 形如 `PACKAGE-vVERSION`。以下命令也可用于 PowerShell，`--dir` 指向一个干净的目录。

```text
gh api repos/OWNER/REPO/contents/rpi-extension.json -H 'Accept: application/vnd.github.raw+json'
gh release view TAG --repo OWNER/REPO --json assets --jq '.assets[].name'
gh release download TAG --repo OWNER/REPO --pattern rpi-extension.json --dir ./release-check
rpi install PACKAGE --github OWNER/REPO
```

在仓库根目录用 `jq` 校验收录元数据中的必填文本字段。

```sh
jq -e '[.name, .description, .descriptionEn] | all(type == "string" and test("[^[:space:]]"))' rpi-extension.json
```

在各目标平台的干净环境中验证安装，再用宿主加载并检查对应扩展。包在 crates.io 上公开发布且 `repository` 指向正确的 Release 仓库时，也验证 `rpi install PACKAGE`。需要复现某个版本时可临时加 `--version VERSION`，但目录展示和收录的命令都不锁定版本。

| 现象 | 检查 |
|---|---|
| 目录未发现仓库 | 检查默认分支根目录的元数据、仓库的公开可见性和 `rpi-extension` topic |
| 安装时报清单缺失 | 检查 `<name>-v<version>` Release 是否已公开、是否有同名 JSON 资产 |
| 安装时报没有目标 | 检查 Release `targets` 的精确三元组，包括 Linux libc 变体 |
| 安装时校验失败 | 对照同一 tag 的资产 URL、大小、归档和动态库哈希 |
| 宿主加载失败 | 核对目标架构、动态链接依赖、宿主版本、SDK ABI 和注册断言 |

完成后交付包含英文显示名和中英文简介的目录元数据、topic、平台归档及 Release 清单、CI 检查与发布流程、README 安装说明和实测结果。README 按扩展实际行为说明权限、网络访问、持久化文件与卸载方式。
