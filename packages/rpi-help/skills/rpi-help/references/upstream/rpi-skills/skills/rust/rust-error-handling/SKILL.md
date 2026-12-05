---
name: rust-error-handling
description: Design or review Rust Result types, error propagation, and recovery across library and application boundaries.
---

# Rust 错误处理

1. 列出调用方可以恢复的失败，并标记它们需要分支处理的条件。公共库 API 为这些条件提供稳定、可匹配的错误类型。
2. 在有新信息的边界添加上下文，例如操作、路径或资源标识。保留底层错误链，避免在多个层级重复记录同一次失败。
3. 在能够决定重试、降级或退出的位置处理错误。检查部分成功后留下的状态，并明确重试是否安全。
4. 用仓库已有的错误类型和惯例实现。验证关键失败路径和调用方看到的错误信息。
