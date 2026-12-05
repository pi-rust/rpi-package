# 官方知识库和源码入口

各 `INDEX.md` 给出所收录文件、对应的固定源码提交和上游 Releases。快照保留上游目录布局和许可文件。源码、发布产物、图片与其他未随包的附件可从同一提交或项目 Releases 查阅。

| 项目 | 随包索引 | 源码入口 |
| --- | --- | --- |
| rpi / pi-rust | [文档、SDK 与宿主](upstream/pi-rust/INDEX.md) | 索引里的固定提交。`crates/rpi-cli` 负责 CLI、TUI 胶合层和 RPC，`rpi-runtime` 负责可嵌入运行时，`rpi-harness` 负责会话执行，`rpi-agent` 负责循环，`rpi-ai` 负责模型协议，`rpi-tools` 负责内置工具，`rpi-extensions` 与 `rpi-plugin-sdk` 负责扩展加载与 ABI，`rpi-durable` 负责持久化执行。 |
| rpi-extension | [扩展文档、目录和各包说明](upstream/rpi-extension/INDEX.md) | [pi-rust/rpi-extension](https://github.com/pi-rust/rpi-extension) 的 `packages/<name>`。服务链路从 `rpi-extcore` 到 HTTP、Web 或 ACP 适配层，节点契约从 `rpi-node-core` 开始。 |
| rpi-package | [发行入口、示例清单和提示词](upstream/rpi-package/INDEX.md) | [pi-rust/rpi-package](https://github.com/pi-rust/rpi-package) 的 `packages/<name>`、`scripts/build_package.py` 和 `.github/workflows/package.yml`。 |
| rpi-plugins | [桌面插件协议、插件清单与用法](upstream/rpi-plugins/INDEX.md) | [pi-rust/rpi-plugins](https://github.com/pi-rust/rpi-plugins) 的 `plugins/<name>/plugin.json`、`crates/` 和 Releases。 |
| WorkrPi / rpi-work | [桌面、移动、节点、插件与架构](upstream/rpi-work/INDEX.md) | [pi-rust/rpi-work](https://github.com/pi-rust/rpi-work) 的 `apps/work-desktop`、`apps/work-mobile`、`apps/work-cli`、`crates/client`、`crates/node`、`crates/transport` 与 `assets/packages`。 |
| rpi-skills | [rpi、Rust 和写作技能及在线博客技能](upstream/rpi-skills/INDEX.md) | [pi-rust/rpi-skills](https://github.com/pi-rust/rpi-skills) 的 `skills/<领域>/<技能>`。 |

## 公开站点

- [rpi 官网](https://rpi.bigfisharc.cn/) · [使用文档](https://rpi.bigfisharc.cn/docs.html) · [扩展与集合包目录](https://rpi.bigfisharc.cn/packages.html) · [发布收录指南](https://rpi.bigfisharc.cn/submit.html)
- [rpi 扩展 crate](https://crates.io/search?q=rpi) · [WorkrPi 发行](https://github.com/pi-rust/rpi-work/releases) · [原生扩展发行](https://github.com/pi-rust/rpi-extension/releases) · [桌面插件发行](https://github.com/pi-rust/rpi-plugins/releases) · [技能 ZIP 发行](https://github.com/pi-rust/rpi-skills/releases)

## 按组件定位源码

- 工具参数和权限行为从扩展包 README、`packages/<name>/src` 的注册代码和测试核对。工具、斜杠命令、启动选项和扩展依赖可能同时出现，按调用入口区分。
- Node / Web / ACP 问题沿实际边界读源码。先定位 CLI 或桌面入口，再查执行、会话归属与传输适配。Work 的本地节点与远程节点各自拥有工作区和会话。
- WorkrPi 源码的 `assets/packages` 与 `crates/node/work-node-runtime/assets/packages` 是内建资源入口。官方示例插件和 release 中的独立插件先确认版本与 `plugin.json` 声明。
- 想了解发布后的真实可用性，查 tag、发布清单和平台资产。想了解源码演进，查对应提交、代码测试和变更记录。
