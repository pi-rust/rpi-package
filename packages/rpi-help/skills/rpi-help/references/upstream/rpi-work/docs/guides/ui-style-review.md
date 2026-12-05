# 界面样式验证

桌面布局以 [消息布局参考](../../design/reui-message-layout/) 为设计输入。使用 `task desktop -- --sample` 可打开原生示例。主题和文件操作见 [GPUI 桌面说明](../../apps/work-desktop/README.md)。

移动端以 Flutter 渲染。布局、主题、连接和输入区的自动化测试位于 [Flutter 测试目录](../../apps/work-mobile/test/)。软键盘、安全区、相机权限和安装图标建议在对应平台设备验证。

修改品牌源或导出图标后，运行已有的资源检查：

```sh
node tests/e2e/verify-brand-assets.cjs
```

该检查对照 SVG 和各平台图标文件。应用窗口、系统启动器和安装后的实际呈现需另行检查。其他当前测试入口见 [测试与构建](../../tests/README.md)。

早期 Web 的截图对比、视口审阅和 WebView 键盘流程见 [历史样式验收](https://github.com/pi-rust/rpi-work/blob/2246984681e9185f04d7ac342f195f4b878b78c2/docs/guides/ui-style-review.md)。
