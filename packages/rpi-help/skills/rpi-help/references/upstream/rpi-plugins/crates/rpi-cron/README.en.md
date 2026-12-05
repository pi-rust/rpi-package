# rpi-cron

[中文](README.md) · English

`rpi-cron` is a native rpi extension for scheduled jobs. A job can run a local command or send a prompt in a separate, non-interactive rpi process. Each job keeps the status, exit code, and output of its most recent run.

![Running git-status and inspecting the resulting success status, exit code, and output with rpi --cron-list](promo/cron-run-en.png)

## Install and load

Run `cargo build --locked -p rpi-cron` from the repository root. From your project directory, load the extension with `rpi --extension <library-path> --cron`. The native extension has been verified with rpi 0.36.0. The host needs a valid model configuration at startup. Local command jobs send no model requests.

The WorkrPi desktop `job-scheduler` 0.2.2 panel needs scheduling capabilities from the node. [Desktop host integration](../../plugins/job-scheduler/HOST_INTEGRATION.md)

## Configure and run

Create `.rpi/cron.json` in your project. This example summarizes open tasks at 09:00 Beijing time on weekdays and runs `git status` every 300 seconds.

```json
{
  "jobs": [
    {
      "id": "weekday-digest",
      "schedule": { "type": "cron", "expression": "0 9 * * 1-5", "offset": "+08:00" },
      "action": { "type": "prompt", "text": "Read TODO.md and summarize the open tasks.", "tools": ["read"] },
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
rpi --cron                       # Run in the foreground. Press Ctrl+C to stop.
rpi --cron-list                  # Show the next trigger and last result as JSON.
rpi --cron-run=git-status         # Run manually while stopped, keeping the next trigger.
rpi --cron=/path/to/jobs.json     # Use a custom config with --cron-list or --cron-run.
```

You can call `--cron-list` while the scheduler is running. Restart the scheduler after editing the configuration. The scheduler runs in its own foreground rpi process and can be managed by a process supervisor. On Unix, use `SIGINT` for a graceful stop, for example with `KillSignal=SIGINT` in systemd.

### Schedules and actions

| Configuration | Meaning |
| --- | --- |
| `{"type":"cron","expression":"0 9 * * 1-5","offset":"+08:00"}` | Five cron fields for minute, hour, day of month, month, and day of week. `offset` is a fixed UTC offset that defaults to `+00:00` and has no daylight saving changes. |
| `{"type":"every","seconds":300}` | Repeat at a fixed interval starting when the scheduler first saves its state. |
| `{"type":"at","time":"2027-01-01T09:00:00+08:00"}` | Run once at the given RFC 3339 timestamp. |
| `{"type":"prompt","text":"…","tools":["read"],"model":"provider/model"}` | Use the same rpi binary and local model configuration. Each run starts a temporary session with extensions, skills, and project context disabled. The `tools` array enables specific built-in tools. Tools are disabled by default, and `model` is optional. |
| `{"type":"command","argv":["git","status","--short"]}` | Run the argument vector directly with the launching user's permissions. Arguments are passed as written. |

`enabled` defaults to `true`. Set it to `false` to pause scheduled triggers while retaining manual runs. `cwd` is optional. It defaults to the project root for a configuration in `.rpi` and to the configuration file's directory elsewhere. Relative `cwd` values resolve from that same base. `timeoutSeconds` defaults to 1800 and accepts values from 1 to 86400 seconds.

Up to four jobs can run concurrently per configuration, with one active run per job. Triggers that occur during a job's active run are skipped. `catchUp` defaults to `true`, which combines missed triggers into one run on restart. Set it to `false` to skip those triggers.

### Run records

The scheduler saves state in `<config-filename>.state/` beside the configuration file. Each job retains its latest result. The first 32 KiB of stdout and stderr are saved separately. If the scheduler crashes, the next startup marks runs left in `running` as `interrupted`. Trigger times are persisted before spawning a child process, preventing a repeat run of the same trigger after restart. A graceful stop cancels active jobs and terminates their process trees. Force-stopping the scheduler on Unix can leave child processes running.

## Open-source sources

- The native implementation reuses commit `e167699` from `rpi-extension`, Copyright (c) 2026 BigFish, under the MIT license. [rpi-extension](https://github.com/pi-rust/rpi-extension)
- The scheduling and isolated prompt session design draw on the MIT-licensed Pi extension. [patimweb-agents/pi-cron](https://github.com/patimweb-agents/pi-cron/tree/9cc0330f2159ecec48b240f1c78a1b0ee3828eed)
- Cron expression parsing and trigger calculation use the MIT-licensed Croner library. [Croner Rust](https://github.com/Hexagon/croner-rust)
