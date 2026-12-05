# rpi-plugins

[中文](README.md) · English

Source repository for WorkrPi desktop plugins. Each directory under `plugins/<name>/` defines a separately released plugin. The Rust code shares a Cargo workspace, with native extension entry points and reusable logic organized into crates.

## Plugin showcase

### Agent Group Chat

[![Three Agents share their views on a community book club in WorkrPi](plugins/agent-group-chat/promo/agent-group-chat-en.png)](plugins/agent-group-chat/README.en.md)

[See how to mention a member and install the plugin](plugins/agent-group-chat/README.en.md)

### Token Usage

[![The WorkrPi Token Usage dashboard shows trends, cache hits, costs, and session totals](plugins/token-usage/screenshots/token-overview-en.png)](plugins/token-usage/README.en.md)

[See the session breakdown and installation guide](plugins/token-usage/README.en.md)

## Install Review Workbench

Use WorkrPi 0.1.38 or a newer compatible version to install the release package. [Review Workbench showcase](plugins/review-workbench/README.en.md)

```sh
rpi-work install review-workbench
rpi-work update review-workbench
rpi-work remove review-workbench
```

Add `--source cdn` once the official mirror carries the release. The CLI needs a local rpi installation and access to the same data directory as the desktop app. You can also import the release package directly in WorkrPi.

1. Download the Review Workbench TAR and its matching `.sha256` file. [Latest stable release](https://github.com/pi-rust/rpi-plugins/releases/latest)
2. On a WorkrPi desktop version that supports plugin TAR imports, open **Settings → Integrations → Resource Catalog → Plugins** and select the TAR. Compare the SHA-256 in the preview with the supplied `.sha256` file before confirming. The local rpi node must be ready.
3. Select `/review-plan` in the session composer. You can also select the review package, skill, and extension in the local project's resource settings. Once the session loads the extension, `/review-checklist` displays a code review checklist.

Installation writes native resources to the local rpi global directory. The plugin's interface contributions appear in the desktop app. Installed global resources remain available in resource settings after removing the desktop registration.

## Scheduled tasks

The `job-scheduler` 0.2.2 desktop panel opens from the clock icon at the far left. It supports creating, editing, pausing, resuming, and testing jobs, along with viewing run results. Desktop availability depends on local scheduling support in the WorkrPi node. [Scheduled Tasks guide](plugins/job-scheduler/README.en.md)

The foreground rpi scheduler can run local commands and prompts on a cron schedule, at fixed intervals, or at a specified time. [Scheduler guide](crates/rpi-cron/README.en.md)

[![rpi-cron runs git-status successfully and records its exit code and Git status output](crates/rpi-cron/promo/cron-run-en.png)](crates/rpi-cron/README.en.md)

## WorkrPi desktop ports

These 10 plugins were selected for their DSH Market scores and compatibility with WorkrPi main. Each plugin's `UPSTREAM.md` records its source project, score, and ported features. [DSH Market scoring](https://github.com/2BingLing/dsh-market#评分体系)

| Plugin | Score | WorkrPi feature |
| --- | ---: | --- |
| [Context Usage](plugins/desktop-context/README.en.md) | 95 | Reads live context utilization for the current session |
| [Task Board](plugins/desktop-taskboard/README.en.md) | 94 | `/work-tasks` creates project cards and moves them through To Do, In Progress, Ready for Review, and Done |
| [Session Notes](plugins/desktop-notes/README.en.md) | 91 | `/work-note` saves recent text messages from the current session as Markdown |
| [Compare Replies](plugins/desktop-agent-compare/README.en.md) | 90 | Runs two independent requests in parallel with the current model and displays both replies |
| [Markdown Files](plugins/desktop-markdown/README.en.md) | 90 | `/work-markdown` reads an outline or creates a project file for editing in the desktop file panel |
| [Git Status](plugins/desktop-git/README.en.md) | 88 | `/work-git` reads the current repository branch, change counts, and commit history |
| [Session Cost](plugins/desktop-cost-meter/README.en.md) | 86 | `/work-cost` sums token usage and costs recorded on the current branch |
| [Session Search](plugins/desktop-session-search/README.en.md) | 84 | `/work-search` searches the current session's main branch by keyword |
| [Token Usage](plugins/desktop-usage-stats/README.en.md) | 82 | Reads live input and output token counts for the current session |
| [Pomodoro Timer](plugins/desktop-pomodoro/README.en.md) | 81 | `/work-focus` stores the timer deadline and completed rounds in the project |

Context Usage and Token Usage use the desktop host's built-in metrics. The remaining plugins run native rpi extensions against the current project and session from WorkrPi's composer buttons or slash menu. Use rpi 0.36.0 or a compatible version, enable the corresponding `desktop-*-native` extension in the project's session resources, and start a new session. Queries and file operations can run without a model. Compare Replies calls the current model twice.

The task board, timer, and exported notes write to `.rpi/desktop-plugins/` in the current project. Session Search, Session Notes, and Session Cost read the current node's native JSONL v4 session records. Compare Replies uses one model with two sets of instructions. Git Status reads repository state with read-only operations. The task board and timer are operated from the desktop composer, with instructions in a right-hand tab.

## Development

- [Plugin and packaging specification](docs/PLUGIN_SPEC.md)
- [Review Workbench manifest](plugins/review-workbench/plugin.json)
- [GitHub build workflow](.github/workflows/build.yml)

Use Rust 1.88 or newer and Python 3.10 or newer.

```sh
cargo test --locked --workspace
cargo build --locked --release --workspace
```

[MIT license](LICENSE)
