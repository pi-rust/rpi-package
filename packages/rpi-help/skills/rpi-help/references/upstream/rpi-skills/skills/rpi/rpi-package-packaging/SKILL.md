---
name: rpi-package-packaging
description: >
  Package an rpi Agent with its skills, instructions, prompt commands and optional
  native extensions. Prepare catalog metadata, build and verify Release archives,
  and test installation and startup with the rpi host.
license: MIT
metadata:
  target: rpi-package
  schema: v1
  reference_repo: https://github.com/pi-rust/rpi-package
---

# 打包并收录 rpi Agent 集合包

先盘点 Agent 需要的技能、常驻指令、工具和原生命令。确认哪些文件随包发布，哪些由用户的工作目录或环境提供。仅打包运行需要的文件，保留技能用到的配套脚本与资源，排除凭据、本地配置、会话和工作区数据。

## 先运行一个最小 Package

复制 [team-review 示例](examples/team-review/) 到独立目录。`rpi-package.json` 选择 `instructions/system.md` 作为常驻指令，并开放 `read`。在目标工作区运行，替换示例路径：

```sh
rpi package install team-review --path /path/to/team-review --scope global --version 0.1.0
rpi package inspect team-review --scope global
printf '%s\n' '{"id":"package-smoke","type":"get_resource_state","version":1}' | rpi run package team-review
```

最后一条需要已配置模型。核对返回的 `package.name`、`instructions` 和 `modelEffectiveTools`。要随包分发技能，在示例目录添加 `skills/技能名/SKILL.md` 和引用文件。要发布给其他用户，从同一包目录生成 ZIP，确保 `rpi-package.json` 位于 ZIP 根目录，并按下文生成 `release.json`。把 Package 作为项目快照安装时，请在会话资源配置显式选 `scope: "project"`。

## 1. 默认分支提供目录收录清单

为公开 GitHub 仓库加上 `rpi-package` topic。目录按这个 topic 发现仓库，从同一仓库的公开稳定 Release 中识别 `<name>-v<version>`，并读取默认分支的 `packages/<name>/rpi-package.catalog.json`。单包仓库可以把收录清单放在根目录。

```json
{
  "name": "example-agent",
  "description": "整理工作区笔记并提炼待办事项的 Agent 集合包。",
  "descriptionEn": "An agent package that organizes workspace notes and extracts action items."
}
```

- `name` 是安装标识，使用以小写字母开头的小写 ASCII 名称，可含数字、连字符和下划线。它须与发布标签和运行时清单一致，也是默认显示名。
- `description` 和 `descriptionEn` 分别是中文和英文简介，均须为非空 JSON 字符串。`nameEn` 可选，`nameZh` 可以省略。
- 提交到默认分支后重新发现，目录会重新检查这两个字段。后台手工编辑过的文案会保留。目录根据 Release 校验结果生成安装命令并判定上架资格。

## 2. 发布标签提供运行时清单

把 `rpi-package.json` 放在发布标签对应的 `packages/<name>/` 中，单包仓库也可放在根目录。打 ZIP 时，包目录里的 `rpi-package.json` 和资源按原相对路径放在 ZIP 根目录。

```json
{
  "schema_version": 1,
  "name": "example-agent",
  "version": "0.1.0",
  "agent": {
    "instructions": ["instructions/SYSTEM.md"],
    "tools": ["read"]
  }
}
```

- `agent.instructions` 填包内相对路径。`agent.tools` 填运行所需的工具名，确保宿主实际提供这些工具。技能按 `skills/<skill>/SKILL.md` 放置，可附上技能引用的文件。
- 可选的 `commands` 可将名称映射到 prompt 命令。每个条目包括 `description`、`kind`（`prompt`）和 `template`（包内路径），可选 `args` 定义字符串参数。参考 [blogs 运行时清单](https://github.com/pi-rust/rpi-package/blob/blogs-v0.1.0/packages/blogs/rpi-package.json)。
- 收录文案集中在 `rpi-package.catalog.json`。宿主严格校验 `rpi-package.json`，只接受运行时契约声明的字段。
- 所有路径必须指向包内文件。归档使用普通文件和目录，排除符号链接、绝对路径、`..` 路径和重复条目。

## 3. GitHub Release 提供安装清单和 ZIP

发布 `<name>-v<version>`，上传 `release.json` 和清单声明的所有 ZIP，再公开稳定 Release。清单的 `schema_version` 固定为 `1`，`name` 和 `version` 与 tag 和 ZIP 里的运行时清单一致。`bytes` 和 `sha256` 由最终上传的 ZIP 字节计算，SHA-256 使用小写十六进制。目录接受的每份 ZIP 上限为 64 MiB，`release.json` 上限为 64 KiB。

- **通用 ZIP**适用于同一份归档可运行在各平台的包。`release.json` 顶层填 `asset`、`bytes` 和 `sha256`，资产名是 `<name>-<version>.zip`。
- **分平台 ZIP**适用于带原生扩展或其他平台专用文件的包。用 `targets` 对象，键为实际目标三元组，例如 `x86_64-pc-windows-msvc`。每个目标包含 `asset`、`bytes`、`sha256`，资产名是 `<name>-<version>-<target>.zip`。
- 两种格式任选一种。目录对照该 Release 的资产名、URL、大小和 GitHub 提供的摘要。安装器按平台选档，下载后重新验证大小和 SHA-256，解包并校验运行时清单。
- 用 CI 从 tag 构建 ZIP 并生成清单。带原生库时锁定来源和版本，校验归档及库文件哈希，把兼容的库放入对应 ZIP 的 `extensions/`，再实测加载。参考 [官方构建脚本](https://github.com/pi-rust/rpi-package/blob/main/scripts/build_package.py)和[发布工作流](https://github.com/pi-rust/rpi-package/blob/main/.github/workflows/package.yml)，按自己的目录和资源调整。

### 在 CI 生成通用 ZIP 和清单

从 `team-review` 示例的包根目录运行。这个示例只包含运行时清单和 `instructions/`。加入技能后，将 `skills` 追加到 `zip` 的文件列表。保留 `-D`，让 ZIP 只写文件条目，解包时由安装器创建目录。

```sh
set -eu
name=$(jq -er .name rpi-package.json)
version=$(jq -er .version rpi-package.json)
asset="$name-$version.zip"
out=$(mktemp -d "${TMPDIR:-/tmp}/rpi-package.XXXXXX")
zip -q -r -D "$out/$asset" rpi-package.json instructions
unzip -tq "$out/$asset"
bytes=$(wc -c < "$out/$asset" | tr -d '[:space:]')
sha256=$(shasum -a 256 "$out/$asset" | awk '{print $1}')
jq -n --arg name "$name" --arg version "$version" --arg asset "$asset" \
  --argjson bytes "$bytes" --arg sha256 "$sha256" \
  '{schema_version: 1, name: $name, version: $version, asset: $asset, bytes: $bytes, sha256: $sha256}' \
  > "$out/release.json"
printf '%s\n' "$out"
```

将输出目录中的 ZIP 和 `release.json` 上传到 `$name-v$version` 的 Release，再用下节的安装命令验证。

## 4. 验证收录与安装

把 `OWNER/REPO`、`NAME`、`VERSION` 和 `CATALOG_PATH` 替换为真实值。发布前可用本地 HTTP 服务托管生成的 `release.json` 和 ZIP，在独立的 rpi 环境测试安装与启动。发布后从 GitHub 再测一次。检查需要的工具、技能和命令是否能实际使用。

```sh
gh api repos/OWNER/REPO/contents/CATALOG_PATH -H 'Accept: application/vnd.github.raw+json' |
  jq -e '[.name, .description, .descriptionEn] | all(type == "string" and test("[^[:space:]]"))'
gh release view NAME-vVERSION --repo OWNER/REPO --json assets --jq '.assets[].name'
rpi package install NAME --manifest https://github.com/OWNER/REPO/releases/download/NAME-vVERSION/release.json
```

请使用 rpi 0.33.0 或更新版本。官方集合包可直接运行 `rpi package install NAME`。安装完成后，先为 rpi 配置模型凭据，再在准备好的工作目录启动 JSONL RPC 会话。下面的命令通过标准输入发送 `get_state`，返回的对应 `response` 应含 `"success": true`。继续测试交互时，由 RPC 客户端发送提示和包命令。

```sh
cd /path/to/workspace
printf '%s\n' '{"id":"package-smoke","type":"get_state"}' | rpi run package NAME
```

| 现象 | 检查 |
| --- | --- |
| 目录报缺简介 | 检查默认分支、包名对应目录及 `description`、`descriptionEn` 的拼写和内容 |
| 目录发现不到 Release | 检查 `rpi-package` topic、tag 格式及 Release 是否公开且为稳定版 |
| 安装找不到平台或哈希不符 | 检查 `targets` 的精确三元组以及实际上传 ZIP 的文件名、字节数和哈希 |
| 安装或启动报清单错误 | 检查 ZIP 根目录的 `rpi-package.json`、包名和版本，以及指令、命令模板和工具是否可用 |

交付时列出收录清单、运行时清单、Release 资产、CI 配置和实际安装测试结果。若 Release 尚未发布，明确标出待发布的 tag 和资产。
