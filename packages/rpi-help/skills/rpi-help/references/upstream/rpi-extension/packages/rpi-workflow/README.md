# rpi-workflow

[简体中文](README.zh-CN.md)

Create, revise, check, and run reusable project workflows in rpi. Each workflow calls ordinary rpi tools in order. Install from the repository root.

Use `list` to find a project workflow, then `get` to inspect the exact revision. Run `check` with the intended inputs before calling `run` and pass that revision when execution must use the reviewed definition.

```sh
rpi install rpi-workflow --path packages/rpi-workflow
```

The extension uses ToolProgram v1 and filtered, conditional session entry writes. Enable the `workflow` tool in the session alongside the tools used by your workflows. Source installation and native smoke tests have been verified with rpi 0.34.0 on macOS arm64.

The extension owns the definition format, validation, and execution lifecycle. Other extensions supply versioned templates and step implementations. [Pi Extensible Workflows architecture reference](https://github.com/vekexasia/pi-extensible-workflows)

## Workflow tool

| Action | Arguments | Result |
| --- | --- | --- |
| `create` | `id` and either `definition` or `template` | Saves and returns revision 1. |
| `update` | `id`, `expectedRevision`, `definition` | Saves a new revision if the expected revision is current. |
| `list` | Optional `after` and `limit` | Returns IDs and latest revision numbers. Pass `nextAfter` to continue. |
| `get` | `id`, optional `revision` | Reads the selected revision, defaulting to the latest. |
| `check` | `id`, optional `revision` and `input` | Returns `healthy` and step diagnostics. Checks reference rules, supplied inputs, provable argument size limits, and active tool names without running steps. |
| `run` | `id`, optional `revision`, `input`, `timeoutMs`, `acknowledgeRunId` | Pins the selected revision at launch. Returns the run status and, on success, the final step's structured tool details as `output`. |
| `status` | `id` | Returns the latest checkpoint for this workflow on the active session branch. |

Definitions persist under `.rpi/workflows/` in the host's workspace directory. Revision files are immutable through the tool. The update operation checks the expected revision and publishes the next file without overwriting a concurrent writer. Old revisions stay available through `get`, `check`, and `run`. The first list page scans the project. Continuation pages may reuse the sorted workflow IDs for up to five seconds while the directory modification time matches. Each page reads current revisions.

`check` uses the current invocation's tool catalog. The host validates actual tool arguments and handles permissions and approvals during execution. Preflight rejects oversized arguments when the known values already exceed the limit. A reference to an earlier step's output is resolved and size-checked when that output exists. Both `run` and `check` use the model-facing `workflow` tool invocation.

## Reuse from another extension

An extension can ship JSON templates as resources or return a template from one of its tools. A template is an object with `schemaVersion: 1`, a stable `id` in `namespace/name` form, a positive integer `version`, and a `definition`. Pass it as `template` when creating a workflow. The new project definition records the template's ID and version and can evolve independently. Step implementations are ordinary host-registered tools.

The [Todo follow-up template](examples/todo-follow-up.json) uses `rpi-todo`. Its first step reads the next Todo ID, its second adds an item, and its third marks that item in progress. Load both extensions and pass the template JSON to `workflow` with `action: "create"` and `id: "follow-up"`. Then use these requests through the `workflow` tool.

```json
{"action":"check","id":"follow-up","input":{"text":"Review the release notes"}}
```

```json
{"action":"run","id":"follow-up","revision":1,"input":{"text":"Review the release notes"}}
```

Argument values can reference any part of the workflow input with `{"$input":"/text"}` or an earlier step's structured `details` with `{"$step":{"id":"list","pointer":"/nextId"}}`. The pointer is a JSON Pointer, with `""` selecting the whole value. Use references as JSON values inside objects or arrays. Tool names, argument keys, and step order are fixed by the definition. Keep secrets out of reusable templates and definitions.

## Checkpoints and interrupted runs

Run state belongs to the current session branch. Each execution writes a guarded checkpoint before dispatch and after the host confirms each outcome. `status` returns the pinned definition revision, run ID, completed step IDs, and any unconfirmed step. Checkpoints store these progress fields and short diagnostics. Workflow inputs and tool output values are held in memory during execution. Tools and the host apply their own history rules to their calls and results.

An `outcome_unconfirmed` checkpoint means the step may already have had effects. The next `run` for that workflow on the branch requires the exact `acknowledgeRunId` after the user reconciles the unresolved effects. It launches a fresh run from step one. A `between_steps` checkpoint contains only confirmed outcomes. Any fresh run starts at step one. `failed`, `stopped`, and `completed` describe a confirmed terminal checkpoint. `status` reads the latest run for the workflow on the selected branch.

Runs support up to 32 sequential steps. Definitions, input, and resolved step arguments have 64 KiB encoded limits. Structured step results are retained up to 256 KiB combined. The default run deadline is 30 seconds, with a maximum of 120 seconds. Cancellation or deadline expiry before the host start call records a stopped checkpoint when the write succeeds. Once the host start call is attempted, interruption can leave the step's outcome unconfirmed. Recovery deliberately requires an explicit new run.

## Verification

```sh
cargo test --locked -p rpi-workflow
cargo clippy --locked -p rpi-workflow --all-targets -- -D warnings
cargo build --locked -p rpi-workflow -p rpi-todo
python3 packages/rpi-workflow/tests/native_workflow_smoke.py \
  --rpi /path/to/rpi \
  --workflow ./target/debug/librpi_workflow.dylib \
  --todo ./target/debug/librpi_todo.dylib
```

The native smoke uses a temporary project, profile and session with a deterministic local model fixture. It exercises template creation, read-only checks, cross-extension execution, revision updates, and recovery from a dispatch checkpoint after branch navigation and process restart.
