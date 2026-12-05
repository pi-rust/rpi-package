# rpi-codegraph

[English](README.md)

在 rpi 中查询 CodeGraph 索引里的源码、符号及静态调用关系。安装插件和上游 CLI，并确保启动 rpi 的环境能在 `PATH` 中找到 `codegraph`。Windows 通过 PowerShell 查找 npm 或 Scoop 安装的命令。

```sh
rpi install rpi-codegraph
npm install -g @colbymchenry/codegraph
```

## 选择项目与查询

可用 `projectPath` 指定可访问的绝对目录。省略或传空字符串时先使用会话工作区，再回退到进程工作目录。调用时如果缺少 `.codegraph/`，先执行 `codegraph init`，随后每次都执行 `codegraph sync`。`codegraph_status` 也会执行这些步骤并报告同步后的状态。只有工作区允许写索引时才使用这些工具。

| 工具 | 用法 |
| --- | --- |
| `codegraph_search` | 按 `query` 搜索符号名或部分名称，返回位置。可用 `kind`、`limit` 缩小范围。 |
| `codegraph_node` | 按 `symbol` 定位定义，可用 `file` 和 `line` 消除歧义，`includeCode` 请求源码。只传 `file` 可按 `offset` 和 `limit` 读取源码，使用 `symbolsOnly` 可返回大纲。 |
| `codegraph_callers`、`codegraph_callees` | 传 `symbol` 查看调用方或被调用方，可加 `file` 和 `limit`。 |
| `codegraph_impact` | 传 `symbol` 查看依赖影响，可用 `file` 消除歧义和用 `depth` 控制深度。 |
| `codegraph_explore` | 传 `query` 查找按文件归组的相关源码，可用 `maxFiles` 控制范围。 |
| `codegraph_files` | 查看已索引文件，可用 `path`、`pattern`、`maxDepth` 筛选，`format` 支持 `tree`、`flat`、`grouped`，可传 `includeMetadata` 控制元数据。 |
| `codegraph_status` | 查看同步后的索引健康状态。 |

先用 `codegraph_search` 找到 `register_plugin`，再把下面的参数交给 `codegraph_node` 查看定义。若改用文件模式且输出被截断，可从后续行继续，例如传入 `{"file":"src/lib.rs","offset":120,"limit":40}`。行号从 1 开始。

```json
{"symbol":"register_plugin","file":"src/lib.rs","includeCode":true}
```

## 输出与执行限制

- 插件将参数交给上游 CLI 处理。省略的字段、可选参数支持和查询上限由实际安装版本决定。旧版本对 `codegraph_node` 的文件模式或定义选择器支持可能有限。
- 成功输出最多 25,000 个 Unicode 字符，截断时另加标记。MCP 握手和查询共用 20 秒响应期限，初始化、同步、启动和清理在该期限之外。取消信号在等待 MCP 响应时检查。
- 索引文件列表受已支持和已索引范围限制。静态调用关系可能遗漏动态调用。结果缺失、过时或歧义时，可用 `read`、`grep` 或 `find` 核对。

`cargo test -p rpi-codegraph` 检查注册参数、响应提取和 Unicode 截断等行为。参见[插件入口和测试](src/lib.rs)。
