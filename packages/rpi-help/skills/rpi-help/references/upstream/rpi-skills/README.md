# rpi-skills

面向 pi-rust 的技能仓库。`skills/` 下按用途划分业务域，每个业务域由流水线生成一个 ZIP。发布清单和 `index.json` 记录版本、校验信息及技能归属。

| 业务域 | 用途与来源 | 技能数 |
| --- | --- | --- |
| [`rpi`](skills/rpi/) | rpi 日常使用、WorkrPi 插件开发、原生扩展开发、资源管理和打包发布 | 12 |
| [`rust`](skills/rust/) | 所有权、资源生命周期、类型设计、错误处理、并发、性能、Cargo 生态与依赖分析 | 17 |
| [`writing`](skills/writing/) | 本仓库的通用技术写作 | 1 |
| [`blogs`](skills/blogs/) | rpi-package 的博客写作、图表、SEO 和运营 | 24 |

随技能保留脚本、模板、参考文件和上游许可证。`blogs` 域的 `write-router` 内另有六个按需读取的写作模式。部分技能依赖来源项目的工作区或工具。

`rpi` 域收录了 rpi-portal 的 Extension 和 Package 发布指南，并依据 pi-rust 文档补充原生资源、扩展开发和 RPC 会话配置。`rust` 域从现有本机技能库引入了 `m01`–`m15` 专题中的 14 项和 `rust-deps-visualizer`，源文件与 [actionbook/rust-skills v2.0.9](https://github.com/actionbook/rust-skills/tree/v2.0.9) 核对，保留随附示例和参考文档，并适配了 rpi 下的 Cargo 检查用法。

## rpi 实操入口

| 任务 | 指南 |
| --- | --- |
| 首次使用 rpi、选择模型、调用技能 | [rpi 使用说明](skills/rpi/rpi-usage/SKILL.md) |
| 写 WorkrPi 桌面按钮、面板或设置，并打包成 TAR | [WorkrPi 桌面插件开发](skills/rpi/workrpi/SKILL.md) |
| 用 Rust 编写原生工具或命令，再发布到各平台 | [原生扩展开发](skills/rpi/rpi-extension-authoring/SKILL.md) · [扩展打包](skills/rpi/rpi-extension-packaging/SKILL.md) |
| 把技能、指令和工具组合成 Agent Package | [Package 打包](skills/rpi/rpi-package-packaging/SKILL.md) |

## 从本地仓库安装技能

在目标项目目录运行以下命令。把 `/path/to/rpi-skills` 换成仓库的本地路径。该示例需要支持 `skills` 子命令的 rpi 版本。使用 `skill` 子命令的版本，将示例中的 `rpi skills` 改为 `rpi skill`。

```bash
rpi skills install rust-borrow-triage \
  --path /path/to/rpi-skills/skills/rust/rust-borrow-triage \
  --scope project
```

用 `rpi skills list --scope project` 查看安装结果。要安装给本机所有项目使用，将 `--scope project` 改为 `--scope global`。

## 下载领域包

从 [GitHub Releases](https://github.com/pi-rust/rpi-skills/releases) 选择版本，并在该版本的 `index.json` 中查询所需领域。将 `v0.1.X` 替换为发布标签，按需调整 `zone`。下面以 `rpi` 域为例，在 macOS 或 Linux 的目标项目目录中运行。

```bash
tag=v0.1.X
release="https://github.com/pi-rust/rpi-skills/releases/download/$tag"
zone=rpi
version=${tag#v}
asset="rpi-skills-$zone-$version.zip"
work=$(mktemp -d "${TMPDIR:-/tmp}/rpi-skills.XXXXXX")
work=$(cd "$work" && pwd -P)

(
  set -eu
  cd "$work"
  curl -fsSL "$release/rpi-skills-$zone.json" -o manifest.json
  jq -e --arg asset "$asset" '.asset == $asset' manifest.json >/dev/null
  digest=$(jq -er '.sha256 | select(test("^[0-9a-f]{64}$"))' manifest.json)
  curl -fsSL "$release/$asset" -o "$asset"
  printf '%s  %s\n' "$digest" "$asset" | shasum -a 256 -c
) && printf '已校验 %s\n' "$work/$asset"
```

下载和校验成功后，按需要选择下面一种安装方式。

### 安装单个技能

```bash
skill=rpi-release
unzip -oq "$work/$asset" "skills/$skill/*" -d "$work" &&
  rpi skills install "$skill" --path "$work/skills/$skill" --scope project --version "$version"
```

### 安装领域下的全部技能

本地安装命令每次接收一个包含 `SKILL.md` 的目录。解压领域包后，用同一个命令逐个安装。

```bash
(
  set -eu
  unzip -oq "$work/$asset" 'skills/*' -d "$work"
  for directory in "$work"/skills/*/; do
    skill=$(basename "$directory")
    rpi skills install "$skill" --path "$directory" --scope project --version "$version"
  done
)
```

`--scope project` 将技能安装到当前项目，`--scope global` 将技能安装到全局作用域。下次启动 rpi 时发现已安装的技能。用 `rpi skills list --scope project` 查看项目安装结果。

也可以用 `rpi package install "rpi-skills-$zone" --manifest "$release/rpi-skills-$zone.json"` 把整个领域安装为全局包。会话资源配置中的 `main_package` 选择相应包名和 `scope: "global"`，并在工具配置中启用 `read`，以便模型读取技能。

## 添加技能

```text
skills/<业务域>/<技能名>/
├── SKILL.md
└── references/   # 可选
```

业务域目录和技能名使用小写字母、数字和连字符。`SKILL.md` 的 YAML frontmatter 必须包含 `name` 和 `description`。`name` 与目录名一致，且在仓库内唯一。技能的脚本和参考资料放在自己的目录内，使用相对路径引用，以便单独安装。

仓库的 `.rpi/settings.json` 将 `./skills` 配置为技能目录。维护者可以在仓库根目录运行 `rpi --project-only` 查看示例。

## 构建与发布

GitHub Actions 在 PR 上校验并打包。每次推送 `main` 后，流水线按该提交在 `main` 第一父链上的序号生成 `v0.1.x`，并发布同版本的各领域 ZIP、清单和 `index.json`。

GitHub Release 验证通过后，工作流将同一批文件镜像到 RustFS。CDN 路径为 `https://assets.bigfisharc.cn/rpi-skills/releases/<标签>/`，可用它替换上面示例中的 `release`。流水线逐个下载 CDN 文件核对 SHA-256，最后验证索引。

镜像需要仓库可用的 Actions secrets `RPI_RUSTFS_ENDPOINT`、`RPI_RUSTFS_BUCKET`、`RPI_RUSTFS_ACCESS_KEY` 和 `RPI_RUSTFS_SECRET_KEY`。可用 `RPI_CDN_BASE_URL` 覆盖 CDN 域名。配置补齐后，可重跑失败的镜像任务，沿用同一个 GitHub Release。
