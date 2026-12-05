# rpi-provider

[简体中文](README.zh-CN.md)

One native extension registers seven inference providers and adds browser
sign-in for the host's OpenAI Responses provider. Models and credentials retain
their own provider IDs in `models.json` and `auth.json`.

| Provider ID | Bundled catalog | Authentication |
| --- | --- | --- |
| `deepseek` | `deepseek-v4-pro`, `deepseek-flash` | `DEEPSEEK_API_KEY` or host-supplied credential |
| `openrouter` | `openrouter/auto` | Browser authorization or `OPENROUTER_API_KEY` |
| `opencode-go` | 33 models, starting with `kimi-k3` | OpenCode Console authorization or `OPENCODE_API_KEY` |
| `llama-cpp` | `local` | Anonymous or `LLAMA_CPP_API_KEY` |
| `proxy` | `default` | Anonymous or `PROXY_API_KEY` |
| `antigravity` | Six models, including `antigravity-gemini-3.8-flash` | OAuth only |
| `openai-codex` | `gpt-6.1-sol`, `gpt-6.1-terra`, `gpt-5.6-luna` | OAuth only |

Use `/providers` in an interactive rpi session to see the IDs, maintainers,
and inference protocols. It also lists `openai`, whose catalog and transport
come from the host. See the repository analysis for the comparison with pi-ai
1.6.0. [Provider coverage](../../docs/provider-gap.md)

## Install and select a model

The workspace pins `rpi-ai`, `rpi-plugin-sdk`, and `rpi-extensions` to `0.31.0`.

```sh
rpi install rpi-provider
# Or select GitHub prebuilt archives explicitly
rpi install rpi-provider --github pi-rust/rpi-extension
rpi --list-models
rpi auth login --provider deepseek
rpi auth check --provider deepseek --json
rpi --provider deepseek --model deepseek-flash
```

`auth check` reports local credential readiness. For `llama-cpp` and `proxy`,
start the compatible server before sending a request. Use its API base URL.

```sh
rpi --provider openrouter --model openrouter/auto
rpi --provider llama-cpp --model local --base-url http://localhost:8080/v1
rpi --provider proxy --model default --base-url http://localhost:8080/v1
```

The host resolves credentials in order from `--api-key`, `auth.json`,
`models.json`, and the provider-specific environment variable. Each credential
belongs to its provider ID. Logging in again replaces the saved credential for
that ID. For API-key providers, `rpi auth login --provider <id> --no-extensions`
uses the host's manual key flow.

Use `rpi update` for prebuilt upgrades. Migrate the old `rpi-providers` package
with `rpi uninstall rpi-providers` followed by `rpi install rpi-provider`. For a
source link, use `rpi package unlink providers` to remove the old link. Unlink
older individual provider packages before linking the bundle, since the host
keeps the first registration for each provider ID. Retain existing credentials
and model configuration.

```sh
# Run from the repository root
rpi package link rpi-provider --path packages/rpi-provider --debug
cargo run -p rpi-provider --bin rpi-llama -- status
```

Use `/reload` or restart after changing a source link. Switch to another
provider before removing the bundle from a live session. `rpi package unlink
rpi-provider` removes the source link. `/provider remove <id>` removes the
configuration for one provider.

## Browser sign-in

### OpenAI and OpenRouter

```sh
rpi auth login --provider openai
rpi auth check --provider openai --json
rpi auth refresh --provider openai
rpi auth login --provider openrouter
rpi auth check --provider openrouter --json
```

For `openai`, paste the full browser callback URL, including its query string,
into the terminal that started login. The callback uses
`http://127.0.0.1:1455/auth/callback`. The extension keeps an installation UUID
in the agent directory and stores the issued client ID with the refresh
credential. Compatible hosts can refresh credentials before requests.

OpenRouter exchanges the browser authorization code for an API key. The
provider's authorization page controls the key's expiry and spending limit.
Log in again after expiry or revocation. Use `rpi auth logout --provider <id>`
to remove a local credential. [OpenRouter OAuth](https://openrouter.ai/docs/guides/overview/auth/oauth)

### OpenCode Go

```sh
rpi auth login --provider opencode-go
rpi auth check --provider opencode-go --json
rpi --list-models opencode-go
rpi --provider opencode-go --model kimi-k3
```

Open the URL printed by the command, confirm the device code in OpenCode
Console, choose a workspace with a Go subscription, and paste the same code
into the terminal. Inference uses
`https://opencode.ai/inference/go/openai/v1/chat/completions`. It uses the
`rpi-provider` user agent and can send the host session ID in
`x-opencode-session`. The workspace controls available models. Refresh rotates
the token, so a workspace API key is an option for independent processes that
share a credential directory. [OpenCode Go](https://opencode.ai/docs/console/go/)

### Antigravity

```sh
rpi auth login --provider antigravity
rpi auth refresh --provider antigravity
rpi auth logout --provider antigravity
```

Set `RPI_ANTIGRAVITY_OAUTH_CLIENT_ID` and
`RPI_ANTIGRAVITY_OAUTH_CLIENT_SECRET` at build time or runtime. Build-time values
take precedence. Both are needed for OAuth actions. Complete browser PKCE
login within ten minutes. A pasted callback URL must carry the matching
`state`. A bare authorization code uses the most recent pending attempt.
The provider keeps up to eight pending attempts and consumes each on use.

The catalog lists `https://cloudcode-pa.googleapis.com`. The built-in route
uses `https://daily-cloudcode-pa.googleapis.com`. A custom model `baseUrl`
overrides both inference and project discovery. Saved credentials may contain
`<access token>|<project>`. The provider sends the token to Google and uses the
project suffix for routing after restart. Older credentials without a suffix
use project discovery. Run `rpi auth refresh --provider antigravity` to renew
expired credentials and persist the project binding.

The catalog and route are adapted from cortexkit/antigravity-auth.
[Source](https://github.com/cortexkit/antigravity-auth) · [License](src/antigravity/LICENSE)

### OpenAI Codex

```sh
rpi auth login --provider openai-codex
rpi auth refresh --provider openai-codex
```

Codex has its own PKCE flow using `http://localhost:1455/auth/callback` and a
public OAuth client. Paste the callback URL or code within ten minutes. Refresh
rotates the refresh token. Logout removes the local credential. The provider
extracts `chatgpt_account_id` from the access token for `ChatGPT-Account-Id` and
rejects access tokens missing the claim.

Codex streams SSE from `https://chatgpt.com/backend-api/codex/responses` using
`openai-codex-responses`. A custom `baseUrl` can be the backend root, a URL
ending in `/codex`, or the complete `/codex/responses` URL. For existing custom
`openai-codex` entries in `models.json`, set the provider and model API to
`openai-codex-responses`. A duplicate entry using `openai-responses` can trigger
“Model … not found in catalog” in the TUI. If the bundled model is sufficient,
remove the duplicate model declaration and retain its OAuth credential.

## DeepSeek and streaming options

DeepSeek defaults to `deepseek-v4-pro` with a catalog context window of
1,000,000 tokens and a preset 16,384 output tokens. `models.json` or request
options can override model defaults. Catalog costs are estimates. [DeepSeek model and pricing reference](https://api-docs.deepseek.com/quick_start/pricing/)

`--thinking off` and non-reasoning models send `thinking.type=disabled`.
The thinking map sends `low` for `minimal` and `low`, `high` for `medium`,
`high`, and `xhigh`, and `max` for `max`. Partial `compat` objects fill in
DeepSeek defaults while honoring explicitly configured fields. Use
`supportsReasoningEffort: false` to suppress `reasoning_effort`, and
`thinkingFormat` to select the thinking switch format. Historical assistant
reasoning is replayed for tool continuations. [DeepSeek thinking mode](https://api-docs.deepseek.com/guides/thinking_mode/)

- Total request timeout and stream idle timeout are independent. The host
  defaults are 600 seconds total and 300 seconds idle. Set
  `--stream-idle-timeout 60` or persist `"streamIdleTimeout": 60` in agent
  `settings.json`. Set the idle timeout to `0` to disable its watchdog.
- Incoming bytes refresh the idle clock even when they only form part of an
  SSE frame. A stalled stream can surface a retryable error.
- Rust callers can set `SimpleStreamOptions.stream_idle_timeout`. Proxy's
  configured timeout is a fallback when the request omits a total timeout.
  llama.cpp management requests use a separate timeout.
- Endpoint and header overrides come from the host execution binding. For Rust
  Proxy callers, request headers take precedence over `ProxyConfig`, then
  model defaults. Header names merge case-insensitively.

## Implementation and verification

`src/lib.rs` exports the bundle once. `src/registration.rs` adapts provider
callbacks to the SDK, and vendor modules supply model catalogs, authentication,
and wire behavior. The SDK owns runtime and client reuse per registration on
lifecycle-aware hosts. Antigravity and Codex keep pending PKCE attempts and
upstream conversation metadata scoped to that registration. Shutdown stops
admission, cancels streaming work, and waits for the SDK runtime to drain.
Legacy hosts without lifecycle hooks use per-request runtimes and isolated
library images. The optional SDK `provider` feature supplies the shared bridge.

Build the dynamic library before running the integration suite. Tests load the
library and exercise provider discovery, credential isolation, response
incrementality, cancellation, timeout handling, and reasoning replay over
loopback. Vendor tests cover OAuth exchanges and wire formats using fixtures and
injected endpoints.
[Bundle tests](tests/bundle.rs) · [Reliability tests](tests/reliability.rs) · [Antigravity tests](tests/antigravity.rs) · [Codex tests](tests/codex.rs)

```sh
cargo build --locked -p rpi-provider
cargo test --locked -p rpi-provider
cargo test -p rpi-provider --test codex
cargo test -p rpi-provider --lib codex
cargo test -p rpi-provider --test antigravity
cargo test -p rpi-provider --lib antigravity
```

Use a compatible rpi CLI for the ignored host tests. They use temporary
configuration and a loopback SSE server. [Host tests](tests/host.rs)

```powershell
$env:RPI_TEST_CLI = 'C:\path\to\pi-rust\target\debug\rpi.exe'
cargo test -p rpi-provider --test host --locked -- --ignored --nocapture
cargo test -p rpi-provider --test reliability --locked -- --include-ignored
```

The ignored live streaming test contacts DeepSeek with `DEEPSEEK_API_KEY` and
can consume quota. It limits output to 1,024 tokens and uses a 45-second timeout.

```sh
cargo test -p rpi-provider --test streaming live_deepseek_extension_stream -- --ignored --exact --nocapture
```

Rust consumers can call `rpi_provider::deepseek::DeepSeekProvider::new(api_key)`
with an explicit credential.
