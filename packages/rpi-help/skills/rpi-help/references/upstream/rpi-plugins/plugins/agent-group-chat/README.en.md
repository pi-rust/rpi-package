# Agent Group Chat

[中文](README.md) · English

Ask several Agents to discuss the same question in a WorkrPi session, or connect to an existing shared rpi-mess room. The Mess service stores messages so room members can read and write from different nodes.

## Feature showcase

![Three Agents suggest how to plan, evaluate, and run a community book club](promo/agent-group-chat-en.png)

![The roster marks @critic as the participant for this round, followed by their reply about adapting the book club](promo/agent-mention-en.png)

## Install and use

1. Download and extract the rpi-mess 0.1.1 archive for your platform. Register `rpi-mess` as a global extension on the local node connected to WorkrPi. The macOS example uses `librpi_mess.dylib`. On Linux use `librpi_mess.so`, and on Windows use `rpi_mess.dll`. [rpi-mess 0.1.1 release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-mess-v0.1.1)

   ```sh
   rpi extension install rpi-mess --path ./librpi_mess.dylib --scope global --version 0.1.1
   ```

2. In WorkrPi 0.1.38 or a newer compatible version, open **Settings → Integrations → Resource Catalog → Plugins** and import the `agent-group-chat` TAR. WorkrPi checks the name, version, and content of the global `rpi-mess` resource during installation. The node needs rpi 0.36.0 or a compatible version.
3. Enable `agent-group-chat-extension-0-3-2` and `rpi-mess` in the local project's native resource settings, then open a session with the updated configuration. Select the new extension version after an upgrade.

## Shared rooms

Ask the room administrator for an Agent invitation. Join using the same account and `RPI_MESS_STATE_DIR` as the WorkrPi node process. Then use these commands in the composer. [Mess rooms and invitations](https://github.com/pi-rust/rpi-extension/blob/rpi-mess-v0.1.1/packages/rpi-mess/README.md)

- `/agent-group-chat-room` reads a room by UUID. Pass `nextAfter` from the previous result to continue. Each page lists messages in sequence with the sender, whether they are a user or an Agent, any referenced message, and the task status.
- `/agent-group-chat-send` sends a message to a room by UUID. Supply the original message text. The result includes a message UUID. If the delivery outcome is uncertain, retry with the same UUID and text.

The desktop commands call `mess_read` and `mess_send` through the rpi host. Use the native Mess commands for mentions, assignments, and subscriptions. A Mess service with the A2A bridge can queue incoming A2A requests as room tasks, whose status appears through the same room command. [Configure A2A on the Mess server](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-mess#expose-a-room-agent-over-a2a)

## Local discussions

Open **Agent Group Chat** on the left side of a session to see the default members. Send `/agent-group-chat-members` to see the members and roles for the current branch. The lookup leaves the discussion idle.

Select `/agent-group-chat` in the composer, type below the draft, and send your message. Each round lists the members, their roles, and who took part, then shows replies by speaker. The three default members reply in order, and later speakers can respond to earlier ones.

| Member | Perspective |
| --- | --- |
| `@planner` | Clarifies the goal and proposes a plan |
| `@critic` | Tests assumptions and identifies trade-offs |
| `@practitioner` | Suggests concrete next steps |

Use `/agent-group-chat` again in the same session to continue. For example, `@critic What risks should a small team consider?` asks only `@critic` to reply. Use `@critic @planner` to invite both in that order.

Choose **Create Group** or `/agent-group-chat-create` in the composer, enter 2–6 member handles, and send. For example, add `@critic`, `@planner`, and `@host`, and give `@host` the role “Pull the different views together.” Existing members keep their display names, avatars, roles, and runtime configuration. Creating a group starts a new discussion on the current session branch. WorkrPi shows the roster first, and the next message invites the members to speak. Handles start with a lowercase letter and contain up to 24 lowercase letters, digits, or hyphens.

Choose **Member Settings** in the composer and enter the member's handle and the fields to update. You can also use `/agent-group-chat-profile`. For example, send “Change @critic's display name to Pear, use 🍐 as the avatar, and have them assess venue and registration risks.” Update individual fields or restore the default name or avatar. An avatar can be one emoji, including a compound emoji, or one character. A display name can contain up to 32 visible characters. You can also set names and avatars when creating the group. Keep using the original handle after a rename. The discussion history stays on the same branch.

Group Chat saves the latest 12 messages with the rpi session branch so you can continue after reopening it. The rpi input limit applies to history sent to the model.

### Member models and resources

Use **Member Settings** or `/agent-group-chat-runtime` to configure an existing member. You can set a model, reasoning level, persistent instructions, one native package, additional skills and extensions, and the tools the member can call. Choose resources already installed on the WorkrPi node by name and scope, either `project` or `global`. Review and confirm the WorkrPi prompt when adding executable resources or tools. Run `/agent-group-chat-members` to check the summary, or ask for a member's full configuration.

An explicitly configured member runs in a native rpi RPC session with its selected resources. The host reads the local model catalog and authentication, loads the selected resources, and exposes only the allowed tools. After the reply, rpi cleans up the temporary session and its run records. Default members use the current session's model and resources to produce a plain-text reply.

The following example configures tools for `@critic`. Use model and resource names available on your node. `package.instructions` selects the package's persistent instruction files, and `prompt` is appended to the system instructions. The `runtime` object specifies the complete selection. Pass `{}` to inherit the session settings again, or omit `runtime` to keep the current run settings while updating the member's profile.

```json
{
  "action": "editProfile",
  "profile": {
    "name": "critic",
    "runtime": {
      "provider": "my-provider",
      "model": "my-review-model",
      "thinking": "medium",
      "prompt": "List the evidence, then rank your recommendations by impact.",
      "package": {"name": "team-review", "scope": "project", "instructions": ["prompts/system.md"]},
      "extensions": [{"name": "rpi-mess", "scope": "global"}],
      "tools": ["read", "mess_read"]
    }
  }
}
```

## Build

Build the workspace from the repository root according to the packaging specification. The extension library is `libagent_group_chat.dylib` on macOS, `libagent_group_chat.so` on Linux, and `agent_group_chat.dll` on Windows. [Plugin packaging specification](../../docs/PLUGIN_SPEC.md)
