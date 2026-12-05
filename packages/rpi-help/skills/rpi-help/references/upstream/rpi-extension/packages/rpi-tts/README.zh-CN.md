# rpi-tts

[English](README.md)

Rust 库通过 TLS WebSocket 将文本发送给 Microsoft Edge Read Aloud，返回 24 kHz、48 kbit/s 的单声道 MP3。调用时提供语音名称。合成需要联网，客户端无需用户 API 密钥。

## Rust 调用

```rust
fn main() -> Result<(), Box<dyn std::error::Error>> {
    let audio = rpi_tts::synthesize("你好。", "zh-CN-XiaoxiaoNeural")?;
    std::fs::write("hello.mp3", audio)?;
    Ok(())
}
```

- `synthesize(text, voice)` 返回完整的 MP3 缓冲区，默认语速 `+0%`、音高 `+0Hz`、音量 `default`。
- `synthesize_stream(text, voice, rate, pitch, volume, should_stop, on_chunk)` 分块交付 MP3，返回结束状态和已交付的字节数。`on_chunk` 在调用线程同步执行，回调返回后才继续读取。
- 两个入口都会创建并驱动 Tokio 运行时。在异步应用中可用 `tokio::task::spawn_blocking` 调用。

## 取消和验证

接收循环在读取轮询之间检查 `should_stop`，轮询间隔为 100 毫秒。建连和请求写入先于这些检查。客户端没有整体合成超时。

交付音频后取消可返回 `StreamEnd::Cancelled`。零音频字节会报错。收到部分音频后连接正常关闭也可能返回 `StreamEnd::Complete`，调用方应结合用途判断音频是否足够。

从工作区根目录运行 `cargo test --locked -p rpi-tts`，可用固定数据验证握手令牌。运行上面的示例会发出实际合成请求。
