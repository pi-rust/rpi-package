# rpi-cron

中文 · [English](README.en.md)

`rpi-cron` 是 rpi 的原生定时任务扩展。任务可以运行本地命令，也可以在独立的非交互 rpi 进程中发送提示词。每个任务保留最近一次运行的状态、退出码和输出。

![在示例仓库手动执行 git-status 任务后，用 rpi --cron-list 查看成功状态、退出码和标准输出](promo/cron-run.png)

## 安装和加载

在仓库根目录运行 `cargo build --locked -p rpi-cron`，再在项目目录用 `rpi --extension <动态库路径> --cron` 显式加载。原生入口已在 rpi 0.36.0 验证。宿主启动时需要有效的模型配置，本地命令任务无需发送模型请求。

WorkrPi 桌面的 `job-scheduler` 0.2.2 面板需要节点提供调度能力。[桌面宿主接入](../../plugins/job-scheduler/HOST_INTEGRATION.md)

## 配置与启动

在项目中创建 `.rpi/cron.json`。下面的配置在工作日北京时间 09:00 汇总待办，每隔 300 秒运行一次 `git status`。

```json
{
  "jobs": [
    {
      "id": "weekday-digest",
      "schedule": { "type": "cron", "expression": "0 9 * * 1-5", "offset": "+08:00" },
      "action": { "type": "prompt", "text": "读取 TODO.md 并汇总未完成事项。", "tools": ["read"] },
      "timeoutSeconds": 120
    },
    {
      "id": "git-status",
      "schedule": { "type": "every", "seconds": 300 },
      "action": { "type": "command", "argv": ["git", "status", "--short"] },
      "timeoutSeconds": 30
    }
  ]
}
```

```sh
rpi --cron                       # 前台调度，Ctrl+C 停止
rpi --cron-list                  # 查看下次触发时间和最近一次结果（JSON）
rpi --cron-run=git-status         # 调度器停止时手动执行，保留原定触发时间
rpi --cron=/path/to/jobs.json     # 使用指定配置，可与 --cron-list、--cron-run 组合
```

`--cron-list` 可在调度进程运行期间调用。修改配置后重启调度进程以生效。调度器运行在独立的前台 rpi 进程中，可以用进程管理器托管。Unix 上使用 `SIGINT` 进行正常停止，例如在 systemd 中设置 `KillSignal=SIGINT`。

### 时间和执行方式

| 配置 | 含义 |
| --- | --- |
| `{"type":"cron","expression":"0 9 * * 1-5","offset":"+08:00"}` | 五字段 Cron，顺序为分、时、日、月、星期。`offset` 为固定 UTC 偏移，默认 `+00:00`。固定偏移无夏令时切换。 |
| `{"type":"every","seconds":300}` | 按固定秒数重复，从首次保存调度状态起算。 |
| `{"type":"at","time":"2027-01-01T09:00:00+08:00"}` | 在 RFC 3339 指定时间执行一次。 |
| `{"type":"prompt","text":"…","tools":["read"],"model":"provider/model"}` | 使用同一 rpi 可执行文件和本机模型配置。每次启动独立的临时会话，关闭扩展、技能和项目上下文。工具默认关闭，可用 `tools` 启用指定的内置工具。`model` 可省略。 |
| `{"type":"command","argv":["git","status","--short"]}` | 用参数数组直接执行，以启动用户的权限运行。命令参数按原样传递。 |

`enabled` 默认为 `true`。改为 `false` 后停止定时触发，仍可手动执行。`cwd` 可选，默认使用 `.rpi` 所属项目的根目录。对其他位置的配置文件，默认使用其所在目录。相对 `cwd` 也基于这个目录。`timeoutSeconds` 默认 1800 秒，范围为 1 到 86400 秒。

每份配置最多同时运行四个任务，同一任务同一时间只运行一份。任务执行期间经过的触发点会跳过。`catchUp` 默认为 `true`，重启时将已错过的触发合并成一次。若设为 `false`，重启时跳过已错过的触发。

### 运行记录

状态保存在配置文件旁的 `<配置文件名>.state/`，每个任务保存最近一次结果。标准输出和标准错误各保留前 32 KiB。如果调度进程崩溃，下次启动时将当时记录为 `running` 的任务标记为 `interrupted`。触发时间在启动子进程前持久化，同一次调度不会在重启后自动重跑。正常停止会取消在跑的任务并终止其进程树。强制终止调度进程时，Unix 上的子进程可能继续运行。

## 开源来源

- 原生实现复用 `rpi-extension` 的 `e167699` 提交，Copyright (c) 2026 BigFish，采用 MIT 许可证。[rpi-extension](https://github.com/pi-rust/rpi-extension)
- 调度和独立提示词会话的设计参考 MIT 许可的 Pi 扩展。[patimweb-agents/pi-cron](https://github.com/patimweb-agents/pi-cron/tree/9cc0330f2159ecec48b240f1c78a1b0ee3828eed)
- Cron 表达式解析和触发时间计算使用 MIT 许可的 Rust 库。[Croner Rust](https://github.com/Hexagon/croner-rust)
