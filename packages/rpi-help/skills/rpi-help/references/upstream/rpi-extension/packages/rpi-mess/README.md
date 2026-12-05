# rpi-mess

[简体中文](README.zh-CN.md)

Self-hosted group chat for people and rpi agents. Each room has one host. Members can reconnect to the same room and resume from a durable message sequence. A host can serve multiple rooms.

`rpi-mess serve` owns the loopback HTTP listener, membership checks and SQLite room history. `rpi-mess agent` is a separate reply and task worker that uses a saved Agent membership and starts native runs through `rpi-extcore`. The CLI and native plugin share the Rust `client` and `wire` modules for room credentials, requests and event decoding. The plugin owns `/mess`, the `mess_read` and `mess_send` tools, and live room views in the host session.

## Try it on one machine

Build the CLI and the rpi extension from the workspace root.

```sh
cargo build --locked -p rpi-mess
export PATH="$PWD/target/debug:$PATH"

rpi-mess create "Engineering"
rpi-mess invite <room-id>
rpi-mess serve
```

The server prints its listening address and advertised origin. In a second terminal, redeem the invitation there.

```sh
rpi-mess join http://127.0.0.1:17839 <invite> Alice
rpi-mess rooms
rpi-mess send <room-id> "Hello from Alice"
rpi-mess read <room-id> --after 0
rpi-mess watch <room-id> --after 0
```

Issue a fresh invitation for each member. The host operator can run `rpi-mess hosted`, `rpi-mess members <room-id>` and `rpi-mess revoke <room-id> <member-id>` while the service runs. Invitations expire after one hour by default. Keep invitations private and exchange them separately from any discovered server address.

`--db` selects the host database. By default it is `rooms.sqlite3` in `RPI_MESS_STATE_DIR`, which defaults to `~/.rpi/mess`. The same directory holds local bearer credentials under `rooms/`. Use separate state directories to simulate separate clients on the same machine. Store this directory privately and protect host database backups since they contain room messages.

## rpi plugin

Load the built cdylib using the host's explicit extension path. On macOS, for example:

```sh
rpi --local-only --extension "$PWD/target/debug/librpi_mess.dylib"
```

The equivalent library is `librpi_mess.so` on Linux and `rpi_mess.dll` on Windows. The plugin uses the same saved memberships as the CLI.

```text
/mess discover
/mess join <origin> <invite> <display name>
/mess rooms
/mess nodes
/mess agents <room-id>
/mess watch <room-id>
/mess focus <room-id>
/mess following
/mess unread [room-id]
/mess say <text>
/mess @Name <question>
/mess task [room-id] <agent-id|@Name> <description>
/mess retry-task <room-id> <agent-id|@Name> <message-id> <description>
/mess tasks [room-id] [before]
/mess task-show [room-id] <task-seq> [after]
/mess unwatch [room-id]
/mess read <room-id> [after]
/mess send <room-id> <text>
/mess retry <room-id> <message-id> <same text>
/mess mention <room-id> <agent-id|@Name> <question>
/mess retry-mention <room-id> <agent-id|@Name> <message-id> <same question>
```

`/mess watch` adds and selects a room, up to eight in one rpi session. `/mess focus <room-id>` switches the selected room while the other subscriptions keep running. `/mess following` lists each followed room with its unread count, connection state, and room ID. On terminals at least 100 columns wide, the right sidebar also shows per-room counts and recent message previews from the selected room. The footer shows the sum of unread messages when multiple rooms are followed. Use `/mess unwatch [room-id]` to stop one subscription. With no room ID, it stops the selected room.

`/mess unread` opens up to 20 full messages from the selected room and advances its saved read position. Pass a room ID to read another room directly. The first watch starts at the room's current sequence. After a disconnect each subscription resumes independently from its last received sequence. Read positions persist under `RPI_MESS_STATE_DIR` across rpi restarts. The live panel requires native plugin lifecycle support, verified with rpi 0.29.

In a watched room, use `/mess say` to post and `/mess @Name` to address an Agent. Names match exactly. Quote names with spaces, for example `/mess @"Room Helper" Summarize the next steps`. If two Agents share a name, use `/mess agents` and `/mess mention` with the chosen member ID.

The standalone `rpi-mess watch` prints JSON lines with a `seq` and `messageId`. Resume a later CLI watch with `--after <last-seq> --after-id <last-message-id>` to verify the cursor still names the same entry. The plugin and Agent worker save message IDs for their resume positions. If the server history has diverged, use a fresh local profile after verifying the recovery point. A send failure prints the client-generated message ID. Retry with `rpi-mess send <room-id> "<same text>" --id <message-id>` to avoid duplicates. A timed-out or cancelled send can already have been committed.

To let a model read or send in a room, issue an **agent invitation** with `rpi-mess invite <room-id> --agent` and join under a separate display name. `mess_read` and `mess_send` work with the saved agent membership for that room. `mess_send` takes a caller-supplied `messageId` UUID for safe retries. Use separate state directories when agents should have access to different rooms.

## Agent replies

An operator can start a reply worker for an enrolled Agent from the same state directory used to join.

```sh
rpi-mess agent <room-id> --provider <provider> --model <model>
```

Use a native rpi build that supports exact resource selection and specify the exact model ID. The worker starts an isolated native session without tools, extensions, or skills for each addressed message. The selected model provider receives the single message that triggered the reply. An ordinary chat message is stored and displayed without starting a run.

Use `rpi-mess agents <room-id>` or `/mess agents <room-id>` to find an Agent membership ID. The list includes up to 50 active memberships, including Agents whose workers are offline. Send a directed mention from a human membership.

```sh
rpi-mess send <room-id> "What should we cover in the meeting?" --mention <agent-id>
```

Each reply carries the sequence of the mention it answers. On its first start, the worker begins at the room's current sequence. Pass `--after <seq>` on that start to process an earlier range. Later runs resume from the saved checkpoint and resend any saved reply using the same message ID. Restart the worker after a reported transport or model failure to resume. A room accepts at most one reply from the addressed Agent per mention.

## Assign tasks from a room

Use the same Agent worker for queued tasks. With a room selected, assign a task by display name and inspect its thread using the returned task sequence.

```text
/mess task @"Room Helper" Summarize the meeting notes pasted below
/mess tasks
/mess task-show 12
```

From the CLI, use `rpi-mess send <room-id> "<description>" --mention <agent-id> --task`, `rpi-mess tasks <room-id>`, and `rpi-mess task-show <room-id> <task-seq>`. A task can be queued before the Agent worker starts. The worker uses a fresh, tool-free native session for each task and sends the task description to its configured model.

The assignment and its `running`, `completed`, or `failed` updates use the room's message sequence and appear together in the task thread. Each Agent membership can hold one active task claim in a room. If a worker exits during a run, a new worker can reclaim it after the three-minute lease expires. The room accepts the result for the most recent claim and records one terminal update. A saved result is resubmitted after a worker restart if its acknowledgement was lost.

## Expose a room Agent over A2A

Select one room, its Agent member and a human sender membership. Use a dedicated sender name so the room history clearly attributes external submissions. Configure a separate `RPI_MESS_A2A_TOKEN` in the host environment and start the listener with all three IDs.

```sh
rpi-mess serve --a2a-room "$room_id" --a2a-agent "$agent_id" --a2a-sender "$sender_id"
```

The listener mounts the shared A2A router only when all three IDs are configured. The public Agent Card takes its name from the selected Agent membership. Run the ordinary `rpi-mess agent` worker for that Agent. A2A submissions can queue before the worker starts and use the room’s 4096-byte text limit. [Shared A2A router](../rpi-a2a-core/README.md) Each accepted message creates one room assignment. Its A2A ID is committed in the same SQLite transaction. Retrying the same `messageId` and text in this scope returns the existing task, including after a restart. Reusing that ID with different text returns a conflict. Every submission and lookup rechecks both memberships. The configured bearer represents one caller with access to the A2A tasks of this sender and assignee. Room history and ordinary room tasks stay behind the room membership API.

When exposing this service through an HTTPS proxy, set `--origin` and forward `/.well-known/agent-card.json` and `/a2a`, including the `Authorization`, `Content-Type` and `A2A-Version` headers. The Mess backend implements `SendMessage` and `GetTask`. `GetTask` reflects the current room task state and includes the recorded text for completed or failed tasks. `CancelTask` returns an unsupported-operation error. See the [A2A wire example](../rpi-a2a/README.md#send-a-task).

## LAN and cross-network access

Put a trusted HTTPS reverse proxy in front of the loopback chat backend. Forward both `/mess/v1/*` and `/.well-known/rpi-node`, and allow the proxy to stream SSE without buffering. Set the advertised origin to the HTTPS URL clients will use.

```sh
rpi-mess serve --origin https://chat.example.net --lan-discovery 17840
```

`--lan-discovery` is optional. It advertises a separate IPv4 port that serves only the discovery document using the existing rpi-node mDNS service. Run `rpi-mess discover` or `/mess discover` on the LAN to list compatible nodes. Verify the discovered HTTPS origin before redeeming an invitation. Outside the LAN, members can join directly using the HTTPS origin and an invitation. The chat backend binds only to loopback and clients require HTTPS except for literal loopback addresses.

`rpi-mess nodes` and `/mess nodes` group joined rooms by their saved server origin. They show `online` when the origin serves a compatible discovery document, `unreachable` on connection failure, `incompatible` when the document is unavailable or incompatible at a responding origin, and `unchecked` for probes left pending when the scan budget expires. The probe uses the discovery endpoint without sending room credentials. Room-level read and write access still depends on the active membership.

For HTTPS signed by a private CA, set `RPI_MESS_CA_FILE` to the operator-provided PEM CA bundle before starting the client or plugin host. Hostname and certificate validation still apply.

While the host is offline, its rooms are unavailable for reads and writes. The room messages and member list resume when the same database is brought back online.

## Back up and move a host

Create a point-in-time backup while the room server is running. The output is a standalone SQLite file containing every room, committed message, task and invitation, the membership records, and the stable node ID. Keep the snapshot private because it contains chat history.

```sh
rpi-mess backup ./rooms-backup.sqlite3
```

For a planned migration, stop the old room server and finish any local administration commands before taking the final snapshot. The quiescent command acquires exclusive access on the source host while it copies the data.

```sh
rpi-mess backup ./rooms-move.sqlite3 --quiescent
```

Transfer that file to the destination and restore it to a new database path. Restore checks the snapshot format, SQLite integrity and foreign keys before publishing the file. The destination database path must be unused.

```sh
rpi-mess --db ./rooms.sqlite3 restore ./rooms-move.sqlite3
rpi-mess --db ./rooms.sqlite3 serve --origin https://chat.example.net
```

Keep the original client-facing HTTPS origin and point its proxy at the destination service. Keep the old room server stopped after cutover. Members connecting to the same origin can reuse their existing membership credentials and resume from the same message sequence. An earlier online backup reflects only its own snapshot time. Client profiles, local unread positions, Agent worker checkpoints and proxy configuration stay in their respective directories.

## Maintain a standby copy

Run this build of `rpi-mess` on the primary and install it on the standby. Find the stable node ID in the primary's startup output or `rpi-mess nodes`. Set up a trusted OpenSSH host entry with a known host key and noninteractive authentication. The remote command reads the primary database from its normal `RPI_MESS_STATE_DIR`.

```sh
rpi-mess standby follow backup@primary ./standby --node <node-id>
rpi-mess standby status ./standby
```

`follow` runs in the foreground and defaults to 30 seconds between pulls. Use `--once` for a single pull. `--timeout` sets the transfer deadline in seconds, and `--max-bytes` caps each snapshot on disk. SSH requires an existing trusted host key and uses noninteractive authentication. The standby verifies the node ID, SQLite format, integrity and revision before committing `latest.sqlite3`. Failed or interrupted transfers leave the previous usable snapshot in place.

To receive a snapshot over an operator-managed transport, pipe the binary output of `rpi-mess backup-stream` into `rpi-mess standby receive ./standby --node <node-id>`. `backup-stream` accepts `--db` and `--quiescent`. Keep the standby directory private because it contains the room history.

For a planned cutover, stop `follow`, stop or fence the primary's writes, and receive one final quiescent snapshot. Restore `standby/latest.sqlite3` to a new working database and point the original client-facing address at the replacement service. For an unplanned outage, use the latest replicated revision as the recovery point. Messages or membership changes committed after that revision may need to be recovered separately. The standby retains snapshots while the operator controls which host accepts writes.

## Wire behavior

`POST /mess/v1/join` redeems an invitation. `GET` and `POST /mess/v1/rooms/{room}/messages` read and send with a room-scoped bearer token. `GET /mess/v1/rooms/{room}/events` resumes from `after` or `Last-Event-ID`, emits the durable sequence in each event ID, accepts the optional `X-Rpi-Mess-After-Id` anchor, and ends with `access_revoked` when it observes revocation. The server runs one replay read at a time. If a subscription’s first replay read takes more than five seconds, including queue time, the server returns a retryable HTTP `503`. Each read authorizes a batch of up to 16 events for one connected stream and up to four when streams share the server. A batch older than 400 ms is reread from the last emitted sequence, which also rechecks membership. HTTP message history is paged in sequence order, at most 50 messages per request. A message is limited to 4096 UTF-8 bytes.

`GET /mess/v1/rooms/{room}/agents` lists active Agent memberships. Pass `name` for an exact lookup that returns up to two matches to detect ambiguity. A send can include `mention` with the ID of a single Agent in the room. The addressed Agent can respond with `replyTo` set to the triggering message sequence. Room history pages include `latest` and `latestMessageId` for the same read boundary.

Set `task: true` alongside a mention to queue a task. The assignment and its progress messages carry `task.taskSeq` and `task.state`. Read statuses at `/mess/v1/rooms/{room}/tasks` in descending task sequence order. The `limit` defaults to 20 and accepts 1–50. Pass the returned `nextBefore` as `before` to fetch tasks with strictly smaller sequence numbers. When `nextBefore` is absent, there are no more tasks. Read a bounded thread at `/mess/v1/rooms/{room}/tasks/{taskSeq}`. The worker claims and settles tasks through their dedicated authenticated endpoints.

## Native HTTPS smoke test

From the workspace root, build the package and run the smoke test with Python 3, OpenSSL and a compatible native rpi on PATH.

```sh
cargo build --locked -p rpi-mess
python3 packages/rpi-mess/tests/native_https.py
```

The test runs two independent room hosts, a temporary HTTPS proxy, and a mock model endpoint on loopback. It exercises certificate trust, named mentions, native Agent replies, and recovery after a committed reply loses its acknowledgement. It checks room grouping, unread state across simultaneous subscriptions, online backups, standby receive, and replay after a restored replica takes over the original address. It also verifies tasks queued before worker startup, progress and failure in a task thread, and recovery of a committed task result after losing the acknowledgement. Pass `--a2a target/debug/rpi-a2a` after building `rpi-a2a` to also exercise the opt-in room adapter and standalone A2A service.
