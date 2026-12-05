---
name: rust-borrow-triage
description: Diagnose Rust borrow checker errors and choose a fix that preserves ownership, lifetimes, and the intended behavior.
---

# Rust 借用错误排查

1. 阅读首个编译错误的跨度和注释，标记借用创建处、最后一次使用和冲突操作。
2. 确认函数或类型实际需要所有权、共享访问还是独占访问。检查引用是否被闭包、迭代器或异步状态保留。
3. 根据冲突选择最小改动。可以缩短借用范围、分开读取和修改，或把独立字段的访问拆开。调用方确实需要拥有数据时再转移所有权或显式克隆。
4. 用对应目标的 `cargo check` 验证修改。有行为变更时运行覆盖该路径的测试。

解释修复时指出原先重叠的借用和修改后的所有权边界。
