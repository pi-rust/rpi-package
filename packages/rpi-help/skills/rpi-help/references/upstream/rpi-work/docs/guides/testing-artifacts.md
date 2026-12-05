# 测试入口与生成产物

使用 [测试入口](../../tests/README.md) 运行 Rust 工作区与 GPUI 测试。Flutter 的单测、静态分析和连接隔离 Rust 节点的测试命令见 [移动端验证](../../apps/work-mobile/README.md#真实节点协议验证)。多平台构建用法见 [CI 构建指南](ci-builds.md)。

仓库根目录的通用检查：

```sh
node --test tests/structure/*.test.cjs
node tools/review/check-structure.cjs
node tools/review/check-node-boundaries.cjs
```

[端到端测试目录](../../tests/e2e/)保留真实节点、原生资源、组件面板、品牌资源和无头服务的验证入口。使用每个脚本自身的参数和 fixture。普通单元测试与隔离 fixture 无需模型凭据。

## 浏览器与设计原型

在仓库根目录运行 `npm ci --prefix tools` 安装浏览器检查依赖，运行 `npm run install-browser --prefix tools` 安装 Chromium。也可通过 `CHROME_PATH` 指定已有浏览器。HTML 原型的预览入口和目录见 [项目结构](project-structure.md)；历史验收记录见 [归档索引](../archive/README.md)。

## 生成产物

| 内容 | 存放位置 |
| --- | --- |
| 测试源码、fixture 和原型 | `apps/`、`crates/`、`tests/`、`design/` |
| 本机截图和运行报告 | `artifacts/` |
| 编译包、构建日志和临时验证数据 | `target/` |

截图和报告由本机或 CI 生成，新 clone 只提供跟踪的源码。分享验证证据时可使用 CI artifact。归档记录中的测试结果对应当时的源码与运行环境。
