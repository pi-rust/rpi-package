# rpi-node-discovery

[English](README.md)

在局域网通过 mDNS 发现和广播 rpi 节点。默认服务类型为 `_rpi-node._tcp.local.`。

## 浏览和广播

用 `MdnsDiscoveryProvider::new()` 创建提供方，调用 `discover(MDNS_SERVICE_TYPE)` 开始浏览。默认等待窗口为两秒，最多保留 128 条观察结果。后续查询从同一浏览器处理变更和撤销。解析结果提供候选地址，客户端随后取回并校验 `/.well-known/rpi-node`。

HTTP 监听器就绪后，用 `publish_http(&identity, port)` 广播该端口，也可用 `publish` 指定主机名。保持提供方和 `MdnsAdvertisement` 句柄存活。停止或释放广播句柄会请求撤销，释放提供方会关闭 mDNS 守护进程。

```sh
cargo test --locked -p rpi-node-discovery
cargo test --locked -p rpi-node-discovery -- --ignored
```

第二条命令包含 IPv4 多播回环验证。

[Rust 用法示例](../rpi-node/README.md#lan-discovery-for-rust-callers) · [实现](src/lib.rs)
