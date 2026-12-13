# rpi Agent Packages

每个 `packages/<name>/` 是一个独立发布的 Agent。启动时，当前目录是工作区。宿主从已安装的包读取 extensions、Skills 和常驻指令，会话按包名、版本和工作目录保存。

## 发行与国内镜像

推送 `<name>-v<version>` 标签后，**Build agent package** 先发布 GitHub Release，再把已发布的 ZIP 和 `release.json` 同步到 `https://assets.bigfisharc.cn/rpi-package/releases/<tag>/`。每个文件都要符合 GitHub 的 SHA-256 和长度，所有 ZIP 通过公网回读校验后才会发布清单。同一版本下已有文件只能复用，内容不一致时任务会失败。

补发历史版本或重试镜像时，在 Actions 里选 **Build agent package → Run workflow**，分支选 `main`，填写 `mirror_tag`（例如 `rpi-devflow-v0.1.0`）。此时忽略 `package`，不会重新构建、打标签或改写 GitHub Release。留空 `mirror_tag` 可按原流程只构建指定包。

镜像使用仓库 Secrets `RPI_RUSTFS_ENDPOINT`、`RPI_RUSTFS_BUCKET`、`RPI_RUSTFS_ACCESS_KEY`、`RPI_RUSTFS_SECRET_KEY`。公网校验地址可通过 Secret 或仓库变量 `RPI_CDN_BASE_URL` 配置。

## 官网收录

给公开仓库加 `rpi-package` topic。默认分支的 `packages/<name>/rpi-package.catalog.json`
用 `description` 填中文简介、`descriptionEn` 填英文简介，两项都是非空字符串。单包仓库也可以把收录文件放在根目录。`nameEn` 可选。

## `rpi-help` 生态帮助助手

`rpi-help` 回答 rpi CLI 和 SDK、原生扩展、Agent Package、Skill、WorkrPi 桌面和移动端、节点及桌面插件的使用、开发、发布与排障问题。包内保存官方文档、技能资料、工具目录、插件清单和指向固定提交的源码索引。运行使用宿主的 `read`、`docs` 和 `bash`，发行包为通用 ZIP。 [源码与资料索引](packages/rpi-help/skills/rpi-help/references/SOURCES.md)

使用支持 Agent Package 的 rpi 宿主安装本地源码并启动，安装命令在仓库根目录执行。启动时切换到实际要查看的工作区。

```sh
rpi package install rpi-help --path "$PWD/packages/rpi-help" --scope global --version 0.1.0
rpi run package rpi-help
```

`rpi run package` 提供 JSONL RPC。客户端可以通过聊天提问，或调用 `/rpi-help {"question":"WorkrPi 在哪里管理桌面插件？"}`。用仓库内的终端 RPC 客户端体验命令时，在当前工作区执行以下命令。将 `rpi` 指向实际使用的二进制。

```sh
python3 scripts/package_command.py --rpi "$(command -v rpi)" rpi-help rpi-help \
  --args '{"question":"如何检查一个扩展已被会话加载？"}'
```

按现有流程构建 `release.json` 和通用 ZIP。`rpi-help-v0.1.0` tag 触发公开发布，发布后可按包名安装。

```sh
python3 scripts/build_package.py rpi-help --out dist/rpi-help
```

维护资料时先更新上游 checkout 的 `origin/main`，再运行 `python3 scripts/sync_help_reference.py --workspace /path/to/rpi-projects`。脚本读取 Git 对象，更新包内 `references/upstream` 及各仓库索引。构建直接使用仓库中已保存的快照。

## `rpi-devflow` 开发工作流

工作流参考 OpenMatrix 的交互问答、任务依赖和验收阶段。安装后，在加载了包资源的会话里通过聊天描述开发任务。 [OpenMatrix](https://www.npmjs.com/package/openmatrix)

1. 先讨论目标和验收条件，用 `rpi-ask-user` 的 `ask_user` 澄清关键决策。
2. 用 `rpi-plan-mode` 的 `plan_mode_start` 进入规划模式，完成只读调查后用 `plan_mode_complete` 提交 Markdown 计划。
3. 根据已提交的计划拆分任务，通过 `rpi-subagents` 的 `delegate_task` 并行执行已就绪且写入范围互不重叠的任务。
4. 父 Agent 检查实际产物，运行适用的检查，逐项报告验收结果。

构建 Apple Silicon macOS 和 Windows x64 的归档与发布清单。GitHub Actions 可按包名构建，`rpi-devflow-v0.1.0` tag 触发发布。

```sh
python3 scripts/build_package.py rpi-devflow --out dist/rpi-devflow
```

使用 rpi 0.34.0 安装发布包。本地构建可通过 HTTP 提供归档目录，再给安装命令传入 `--manifest <URL>/release.json`。

```sh
rpi package install rpi-devflow
```

rpi 0.34.0 的 `rpi run package` 使用固定资源配置，宿主会拒绝规划模式切换工具集。该版本可在目标项目目录启动普通 rpi 会话，直接加载已安装包的扩展和指令，再通过聊天描述任务。

**macOS**

```sh
bundle="${RPI_CODING_AGENT_DIR:-$HOME/.rpi/agent}/packages/rpi-devflow"
rpi --local-only --no-skills --no-prompt-templates \
  --extensions-dir "$bundle/extensions" \
  --append-system-prompt "$(cat "$bundle/instructions/SYSTEM.md")" \
  --tools read,bash,edit,write,docs,ask_user,plan_mode_start,plan_mode_complete,delegate_task
```

**Windows PowerShell**

```powershell
$agentDir = if ($env:RPI_CODING_AGENT_DIR) { $env:RPI_CODING_AGENT_DIR } else { Join-Path $HOME '.rpi/agent' }
$bundle = Join-Path $agentDir 'packages/rpi-devflow'
$instructions = Get-Content (Join-Path $bundle 'instructions/SYSTEM.md') -Raw -Encoding UTF8
rpi --local-only --no-skills --no-prompt-templates `
  --extensions-dir (Join-Path $bundle 'extensions') `
  --append-system-prompt $instructions `
  --tools 'read,bash,edit,write,docs,ask_user,plan_mode_start,plan_mode_complete,delegate_task'
```

JSONL RPC 客户端可在启动命令后加 `--mode rpc`，用 `prompt` 发起工作流。收到 `ui_dialog_request` 后，用同一 `requestId` 发送 `ui_dialog_response`。包提供 `/om {"task":"实现…"}`，该入口需要支持规划工具的原生 Package 会话。

## `blogs` 示例包

资源来自相邻 `blogs` 项目的 `36ac7055fd7489db2aae17d1e1fc41ddec51fd54`，用同一套博客写作和验收流程。`review` 是为验证指令接口加的入口，调用原有的写作路由和审稿方法。

| 包内路径 | 内容 |
| --- | --- |
| `instructions/SYSTEM.md` | 原项目 `.rpi/SYSTEM.md`，逐字节保留 |
| `skills/` | 11 个默认 Skills，含 `write-router` 的 6 个按需题材模式及配套文件 |
| `optional-skills/` | 13 个按需 Skills 及配套文件 |
| `extensions.lock.json` | MCP Adapter、Voice、WebFetch、WebSearch 的正式发布版本与归档和库文件校验值 |
| `extensions/` | 构建时按目标平台装入上面四个扩展的原生库 |
| `commands/review.md` | 将 `review` 指令接到原有博客审稿流程 |

上游正式预编译库替代 `blogs/.rpi/extensions` 里现存的 Windows DLL。新版 MCP adapter 的工具名是 `mcp_list`、`mcp_call`、`mcp_resource` 和 `mcp_request`，包沿用其余原项目默认工具。创作和验收所需的文章、Zola 站点、项目脚本以及用户的 MCP 配置由工作区和运行环境提供。`skills/.ignore` 保留 `skills/README.md` 的索引用途，使精确发现只注册实际 Skills。

## 构建与本地验证

```sh
python3 scripts/build_package.py blogs --out dist
cargo build --locked --manifest-path ../pi-rust-wt-package-demo/Cargo.toml -p rpi-cli --bin rpi
python3 scripts/smoke_blogs.py \
  --rpi ../pi-rust-wt-package-demo/target/debug/rpi \
  --blogs ../../blogs
```

构建输出 `release.json` 和两份 ZIP，分别供 Apple Silicon macOS 和 Windows x64 使用。脚本逐字节核对两份归档里的 Skills 和系统提示词，校验 4 个平台扩展的 SHA-256。运行测试通过本机 HTTP 安装，使用测试模型驱动宿主真实的 `read` 读取已安装的写作路由、审稿规则和 `blogs` 工作目录中的文章，并验证会话恢复。

GitHub Actions 手动运行生成归档，`blogs-v0.1.0` tag 触发 GitHub Release。发布后可按名称安装，也可用 `--version` 或 `--manifest URL` 指定版本或发布清单。

```sh
rpi install package blogs
cd ~/work/blogs
rpi run package blogs
```

原型宿主通过 JSONL RPC 提供 `list_package_commands` 和 `invoke_package_command`。终端示例在 `blogs` 目录运行。

```sh
python3 /path/to/rpi-package/scripts/package_command.py \
  --rpi /path/to/demo/rpi blogs review \
  --args '{"path":"content/blog/ddd-architecture.md"}'
```
