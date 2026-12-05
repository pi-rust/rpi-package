# rpi-stdio

[English](README.md)

为独占标准流的 Tokio 协议适配器提供可取消的字节输出。`rpi_stdio::stdout()` 返回实现 `AsyncWrite` 的输出端。Unix 和 Windows 分别处理继承管道的非阻塞写入，其他输出目标使用 Tokio 标准输出。

使用 `write_frame` 写入调用方已序列化的帧，传入代表输入 EOF 的 `watch::Receiver<bool>` 和 `WriteTimeouts`。`live: None` 允许在输入仍开启时持续等待背压。输入 EOF 后使用 `after_eof` 预算，每次取得写入进展都开始新的空闲计时。

调用方拥有帧格式、队列和关闭策略。写入超时或取消时，已有部分字节可能发出，适配器应根据协议决定是否关闭流。ACP 和 MCP 服务端通过这一库输出各自的协议帧。

```sh
cargo test --locked -p rpi-stdio
```

[字节写入实现与测试](src/write.rs)
