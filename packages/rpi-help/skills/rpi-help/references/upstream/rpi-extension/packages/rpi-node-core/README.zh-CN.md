# rpi-node-core

[English](README.md)

提供与传输无关的 Rust 节点契约。节点宿主、扩展和协议适配器共享节点身份、manifest、绑定和能力。

- `NodeManifest` 声明扩展角色、绑定和能力，每项能力注明其来源协议。
- `NodeReady` 表示 stdio 就绪帧。`NodeDiscoveryDocument` 表示 `/.well-known/rpi-node` 文档。两者都校验外层绑定和能力与嵌入的 manifest 一致。
- `DiscoveryObservation` 表示发现结果，可附带定位信息、身份或外部协议原始描述。

`node_id` 标识持续存在的节点，`owner_epoch` 标识本次拥有者。A2A、MCP、ACP 可以作为单独绑定一起声明。发现结果提供连接线索，连接方仍需按对应协议认证和协商能力。

```sh
cargo test --locked -p rpi-node-core
```

[类型和校验](src/lib.rs) · [节点架构](../../docs/architecture/node-core.md)
