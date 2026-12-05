# rpi-codemode

[English](README.md)

`codemode` 在 QuickJS 中执行一段 JavaScript 异步函数体，调用本次宿主调用已启用的工具。适合在一次工具调用里读取多个结果、筛选数据并返回摘要。

## 安装与兼容性

```sh
rpi install rpi-codemode
```

宿主需提供 ToolProgram action 30、协议 v1，以及 `resultEnvelope`、`hostAccounting`、`parentProgress`、`losslessValues`、`resultReferences` 和 `contentAttachments`。六项能力的值都须是整数 `1`。宿主在调用时注入绑定信息。使用 `--tools` 时，同时启用 `codemode` 和要调用的工具，例如 `--tools read,codemode`。

## 查询目录与执行代码

先用 `list` 查询本次调用可见的工具和参数。返回的 `nextOffset` 可用于下一页，直到它为 `null`。`offset` 默认 `0`，取值 `0–1024`。`limit` 默认 `32`，取值 `1–128`。

```json
{"action":"list","offset":0,"limit":32}
```

`execute` 为默认操作。下面用 `read` 读两个文件，并汇总各自的内容块数量。`timeoutMs` 默认 `30000`，取值 `1–120000`，执行时包含目录发现。`list` 调用可以省略它，提供时也会校验取值。`code` 必须是非空白的 JavaScript 异步函数体，最多 65,536 UTF-8 字节。

```json
{
  "code": "const [a, b] = await Promise.all([tools.read({path:'Cargo.toml'}), tools.read({path:'packages/rpi-codemode/Cargo.toml'})]); return {rootBlocks:a.content.length, crateBlocks:b.content.length};",
  "timeoutMs": 30000
}
```

可用 `tools.<名称>(参数)` 或 `tools.call(名称, 参数)` 调用工具，参数必须是 JSON 对象。名称含标点或与 `call`、`list`、`emit`、`result`、`release` 冲突时用 `tools.call`。`tools.list()` 返回当前目录的副本。`print` 和 `console` 写入有上限的日志。并发是否成立还取决于宿主对各子工具的调度和审批。

## 返回结果

- 普通 JSON 返回程序摘要。返回带有自有 `content` 属性的对象时，程序可以把文本或图片块加入输出。
- `tools.emit(result, indices)` 可按顺序组合内容。省略 `indices` 或传 `null` 选全部块，`[]` 选零块。显式索引从零开始，允许重排和重复，最多 128 个非负整数。
- `tools.result(result)` 选定单个原生结果，保留其内容、详情和原生错误状态。子工具报错后，可从捕获的 `error.result` 选取该结果。每次只能选一次，并且该程序不能同时调用 `tools.emit`。终止型子工具结果会直接交给宿主。
- 超过 1 MiB 的原生结果以只读凭据表示。访问字段会尝试在来宾堆中载入整个结果。`tools.emit` 或 `tools.result` 可直接转交凭据。用完且未选入输出时可用 `tools.release` 释放。释放后无法再读取或转交。

## 资源和权限边界

每棵调用树最多启动 128 次，最多八个并行启动，无溢出队列。单程序最多保留 16 个大型结果凭据，调用树共享 64 MiB 原生保留配额。来宾堆为 32 MiB，栈为 256 KiB。生成的内联内容最多 128 块和 1 MiB，最终元数据封装也单独限制为 1 MiB。原生引用内容的选择上限是 128 个部分或内容块，以及含诊断预留空间的 32 MiB 序列化数组。

来宾程序没有直接访问文件系统、网络或进程的接口。调用的工具仍使用宿主权限和审批。正则表达式和依赖正则的字符串操作不受支持。超时和取消由运行时协作处理，已发生的工具副作用会保留。生命周期或资源错误可终止程序，即使来宾捕获了异常。等待重要调用完成后再返回。

`cargo test --locked -p rpi-codemode` 覆盖能力协商、取消、资源上限和原生结果转交。宿主接口和跨组件验证范围分别见[宿主协议](../../docs/codemode-host-contract.md)和[验证矩阵](../../docs/codemode-full-parity-matrix.md)。
