# rpi-voice

[English](README.md)

在 rpi 终端界面中使用麦克风输入和语音播放。自动朗读默认关闭，开启后通过 Microsoft Edge TTS 合成，并按回复顺序播放。

## 语音命令

| 命令 | 行为 |
| --- | --- |
| `/voice` | 录音并转写，默认将结果放入可编辑草稿 |
| `/voice on` 或 `/voice off` | 开启或关闭自动朗读 |
| `/voice auto` | 开启连续对话，读完回复后继续监听 |
| `/voice ptt` | 输入框为空时按住指定键说话，松开后转写 |
| `/voice output draft` 或 `/voice output send` | 选择草稿或直接提交 |
| `/voice stop` | 停止当前朗读 |
| `/voice model` 或 `/voice model download` | 查看转写引擎和模型状态，或预下载本地模型 |

支持定位面板的宿主可用 `/pet auto` 显示面板并开始连续对话，用 `/pet quiet` 暂停监听和朗读，用 `/pet off` 关闭面板。

## 转写和录音配置

- 默认使用本地 SenseVoice。首次使用会下载缺失的模型文件，可用 `RPI_STT_MODEL_DIR` 指定包含 `model.int8.onnx` 和 `tokens.txt` 的目录。默认目录为 `~/.rpi/agent/models/sense-voice`，设置 `RPI_CODING_AGENT_DIR` 时从该目录的 `models/sense-voice` 查找。
- `RPI_STT_ENGINE=api` 会发送 WAV 到 `RPI_STT_API_BASE` 指定的兼容接口。默认模型为 `whisper-1`，可用 `RPI_STT_MODEL` 覆盖。`RPI_STT_API_KEY` 优先于 `OPENAI_API_KEY`。`RPI_STT_ENGINE=auto` 会在本地模型准备失败时使用 API。
- `RPI_VOICE_DRAFT_MS` 默认 `2000`，设为 `0` 可等待手动提交。普通录音上限默认 20 秒，尾部静音阈值默认 1.2 秒，可分别通过 `RPI_VOICE_RECORD_MS` 和 `RPI_VOICE_SILENCE_MS` 调整。
- 按键说话默认使用空格键，长按 600 毫秒开始录音，单次上限 60 秒。可用 `RPI_VOICE_PTT_KEY`、`RPI_VOICE_PTT_HOLD_MS` 和 `RPI_VOICE_PTT_MAX_MS` 调整。
- `RPI_VOICE` 默认使用 `zh-CN-XiaoxiaoNeural`。朗读会把处理后的文本发送给 Microsoft。本地转写和语音合成可同时使用。

从工作区根目录运行 `cargo build -p rpi-voice --release --no-default-features` 可构建仅使用 API 转写的版本。
