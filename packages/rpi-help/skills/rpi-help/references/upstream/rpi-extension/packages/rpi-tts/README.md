# rpi-tts

[简体中文](README.zh-CN.md)

Rust library for synthesizing speech through Microsoft Edge Read Aloud. It sends
utterance text over a TLS WebSocket and returns 24 kHz, 48 kbit/s mono MP3.
Callers supply a voice name. The service requires network access and the client
requires no user API key.

[rpi-voice](../rpi-voice/README.md) streams audio into its playback pipeline.
The [HTTP adapter](../rpi-httpcore/src/server/system.rs) collects an MP3 response
using `spawn_blocking`. Audio playback and speech recognition belong to the
callers.

## Rust API

Use `rpi_tts::synthesize` when the consumer needs a complete MP3 buffer. The
wrapper uses rate `+0%`, pitch `+0Hz`, and volume `default`.

```rust
fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mp3 = rpi_tts::synthesize("Hello from rpi.", "en-US-AriaNeural")?;
    std::fs::write("hello.mp3", mp3)?;
    Ok(())
}
```

Use `synthesize_stream(text, voice, rate, pitch, volume, should_stop, on_chunk)`
to consume MP3 bytes as they arrive. It returns `Result<(StreamEnd, usize), String>`.
The count is the sum of the bytes passed to `on_chunk`. The synchronous callback
runs on the calling thread and controls when the next socket read can proceed.
Both APIs create and drive a Tokio runtime. Call them from a synchronous thread
or use `tokio::task::spawn_blocking` in an async application.

Use the voice name accepted by the service, such as `zh-CN-XiaoxiaoNeural`
for Mandarin. Track bytes in `on_chunk` if you need a count even when
synthesis fails after delivering partial audio.

## Failure and cancellation

- The client checks `should_stop` during the receive loop, including between
  100 ms read polls. Connection setup and request writes precede these checks.
  The poll interval gives cancellation opportunities. The client has no overall
  synthesis deadline.
- A cancelled receive loop returns `StreamEnd::Cancelled` when it has already
  delivered audio. Any termination with zero audio returns an error. A clean
  socket close or end of input after audio can return `StreamEnd::Complete`,
  so this status alone cannot verify that the server completed the utterance.
- The Edge endpoint can change independently of the library. Connection and
  WebSocket errors surface as strings. Streaming callers may already have used
  some bytes by the time an error arrives.

## Local verification

From the workspace root, run `cargo test --locked -p rpi-tts`. The unit test
checks the handshake token against a fixed reference fixture without connecting
to Microsoft. The API example makes a live synthesis request when run.
