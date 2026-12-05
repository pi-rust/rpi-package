# rpi-lens

[English](README.md)

`code_lens` 在指定目录运行一种预设的 Git 或 Cargo 检查，返回退出码和诊断文本。

```sh
rpi install rpi-lens
```

## 使用方法

`{}` 使用默认的 `diff` 检查和 60 秒等待时间。要从仓库根目录检查此包的格式，可以传入以下参数。

```json
{"check":"fmt","cwd":"packages/rpi-lens","timeoutSeconds":45}
```

| `check` | 执行的命令 |
| --- | --- |
| `diff` | `git diff --check`，检查已跟踪文件未暂存变更中的空白错误。 |
| `cargo` | `cargo check` |
| `fmt` | `cargo fmt -- --check` |
| `clippy` | `cargo clippy -- -D warnings` |

`cwd` 指定子进程目录。相对路径从会话工作区解析，缺少工作区时用进程工作目录。省略或传空字符串时直接使用同一个默认目录。相关可执行文件需要在 `PATH` 中，格式和 lint 检查还需要安装 rustfmt 或 Clippy。Cargo 检查可能运行构建脚本、访问网络并写入构建缓存。

`timeoutSeconds` 的取值范围为 1–120，运行时将无符号整数限制到该区间，其他类型或值使用 60 秒。工具返回 `check=<检查项> exit=<退出码>`，随后依次展示标准输出和标准错误。非零退出码作为诊断正常返回。无数字退出码时显示 `-1`。启动、等待、输出收集或超时失败会返回工具错误。

## 执行限制

等待期限针对直接子进程。超时会终止并等待该进程，无部分输出，后代进程可能继续运行。标准输出和标准错误在子进程退出后收集，输出过多时可能填满管道而触发超时。文本收集后按 UTF-8 字符边界截到 40,000 字节，再附加截断标记。此上限约束返回的文本。工具只执行表中的固定命令。

`cargo test -p rpi-lens` 检查注册参数和未知检查项。参见[工具入口和测试](src/lib.rs)。
