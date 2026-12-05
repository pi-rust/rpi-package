# Provider extension gap against upstream pi-ai

Analysis only: this document records what `packages/rpi-provider` ships today,
what the upstream Pi provider catalog (`@earendil-works/pi-ai`) contains, and
which parts are missing or blocked. It changes no runtime code and no host ABI.

Baseline: `@earendil-works/pi-ai` **1.6.0** (npm latest at the time of writing,
43 built-in providers, 1853 catalog entries). The copy used for the local
comparison was 0.84.3 (40 providers, 1312 entries); it is older than this
extension's own model data (`gpt-6.1-sol` / `gpt-6.1-terra` are already in
`src/codex/catalog.json`), so 1.6.0 is the reference. Numbers were taken from
each provider's `dist/providers/data/<id>.json` and `dist/providers/all.js`:

```sh
npm pack @earendil-works/pi-ai@1.6.0 && tar xzf earendil-works-pi-ai-1.6.0.tgz
python3 - <<'PY'
import json, glob
for f in sorted(glob.glob('package/dist/providers/data/*.json')):
    d = json.load(open(f))
    print(f, {api: len(v.get('models', v)) for api, v in d.items()})
PY
```

## What the extension ships today

One dynamic library (`rpi-provider`, SDK pinned to `=0.31.0`), seven providers,
47 catalog entries:

| provider | models | wire API | auth | implementation |
| --- | --- | --- | --- | --- |
| `deepseek` | 2 | `openai-completions` | `DEEPSEEK_API_KEY` | SDK protocol + DeepSeek compat defaults |
| `openrouter` | 1 (`openrouter/auto`) | `openai-completions` | `OPENROUTER_API_KEY` or browser authorization | SDK protocol + referer/title headers |
| `opencode-go` | 33 chat models | `openai-completions` | `OPENCODE_API_KEY` or browser authorization | SDK protocol + session routing header |
| `llama-cpp` | 1 (`local`) | `openai-completions` | optional | local server + `/v1/models` management |
| `proxy` | 1 (`default`) | `openai-completions` | optional | generic OpenAI-compatible proxy |
| `antigravity` | 6 | `google-generative-ai` (Cloud Code Assist envelope) | OAuth only | own conversion, SSE, project discovery |
| `openai-codex` | 3 | `openai-codex-responses` | OAuth only | own Responses conversion + SSE |

The host core already implements three wire protocols without any extension:
`anthropic-messages`, `openai-completions`, `openai-responses`
(`rpi_ai::providers`). The built-in catalog includes 7 Claude models,
1 GPT model and 2 Magpie routes.
The extension also registers ChatGPT subscription OAuth for the host's built-in
`openai` provider.

## Upstream baseline (pi-ai 1.6.0)

43 providers, 1853 catalog entries, tagged `chat` / `image` / `classifier`.
Wire APIs:

`anthropic-messages`, `openai-completions`, `openai-responses`,
`azure-openai-responses`, `openai-codex-responses`, `bedrock-converse-stream`,
`google-generative-ai`, `google-vertex`, `mistral-conversations`, `pi-messages`,
`openrouter-images`, `typesafe-system-one`, `openai-decisions`,
`cloudflare-workers-ai-system-one`.

OAuth-capable providers (9): `anthropic`, `github-copilot`, `kimi-coding`,
`meta`, `openai`, `openai-codex`, `openrouter`, `radius`, `xai`. The flows use
two mechanisms: RFC 8628 device code (`github-copilot`, `kimi-coding`, `meta`,
`xai`, optional `radius`) and a loopback callback server with a manual-paste
fallback (`anthropic`, `openrouter`, `radius`).

Cloud-credential providers (3) live outside the API-key/OAuth split:
`amazon-bedrock` (AWS credential chain, profile, bearer token),
`google-vertex` (API key, ADC, service account), `azure` (endpoint + deployment).

## Gap A — catalog-only providers (no new protocol required)

Two host rules shape this bucket. `ExtensionSnapshot::provider_manifest` returns
a manifest only for an id that also registered an implementation, and
`manifests_from_session` iterates that registered list — a declaration alone is
invisible. `RuntimeFactories::configure_with_oauth` prefers the extension factory
registered for the provider and API, and falls back to the host protocol factory
when there is no match. For models that only need the built-in wire behavior,
the extension factory can delegate to the SDK. The SDK has a `completions`
bridge, and `responses` and `anthropic-messages` can use wrappers around the
public `rpi_ai::providers` types.

| provider | models | wire API | env |
| --- | --- | --- | --- |
| `anthropic` | 18 (core ships 7) | `anthropic-messages` | `ANTHROPIC_API_KEY` |
| `openai` | 47 (core ships 1) | `openai-responses` | `OPENAI_API_KEY` |
| `huggingface` | 87 | `openai-completions` | `HF_TOKEN` |
| `vercel-ai-gateway` | 305 | `anthropic-messages` | `AI_GATEWAY_API_KEY` |
| `groq` | 7 | `openai-completions` | `GROQ_API_KEY` |
| `together` | 16 | `openai-completions` | `TOGETHER_API_KEY` |
| `nvidia` | 12 | `openai-completions` | `NVIDIA_API_KEY` |
| `baseten` | 15 | `openai-completions` | `BASETEN_API_KEY` |
| `ant-ling` | 3 | `openai-completions` | `ANT_LING_API_KEY` |
| `cerebras` | 2 | `openai-completions` | `CEREBRAS_API_KEY` |
| `moonshotai` / `moonshotai-cn` | 6 + 6 | `openai-completions` | `MOONSHOT_API_KEY` |
| `zai` / `zai-coding-cn` | 7 + 4 | `openai-completions` | `ZAI_API_KEY`, `ZAI_CODING_CN_API_KEY` |
| `xiaomi` + `-token-plan-ams/-cn/-sgp` | 3 + 2 + 2 + 2 | `openai-completions` | `XIAOMI_API_KEY`, `XIAOMI_TOKEN_PLAN_*_API_KEY` |
| `qwen-token-plan` + `-cn` + `-individual` + `-individual-cn` | 20 + 20 + 13 + 13 | `openai-completions` | `QWEN_TOKEN_PLAN_*_API_KEY` |
| `minimax` / `minimax-cn` | 4 + 4 | `anthropic-messages` | `MINIMAX_API_KEY`, `MINIMAX_CN_API_KEY` |
| `xai` | 4 | `openai-responses` | `XAI_API_KEY` |
| `meta` | 7 | `openai-responses` | `META_API_KEY` |
| `kimi-coding` | 6 | `openai-completions` | `KIMI_API_KEY` |

That is 27 provider ids and about 635 catalog entries reachable without a single
new protocol implementation. `openai` excludes its one `openai-decisions`
classifier model and `vercel-ai-gateway` its 27 `typesafe-system-one` models:
both are new-protocol entries in the same provider id (see Gap D-1).

Three import constraints apply to this bucket:

1. **`thinkingFormat` is a closed enum in the host.** `rpi_ai::model::OpenaiThinkingFormat`
   accepts only `openai` and `deepseek`, while upstream 1.6.0 also emits
   `qwen`, `qwen-chat-template`, `chat-template`, `zai`, `baseten`, `ant-ling`,
   `together`, `openrouter` and `string-thinking`. Each of those branches is
   effort-dependent, so a static `samplingParams` cannot stand in for them.
   Because `ProviderManifest` is `deny_unknown_fields` and the whole declaration
   is parsed as one array, one unrepresentable enum value drops **every**
   provider in that `declare` call — the import must omit those models or the
   host enum must grow first. Affected: `together` (15), `zai` (7),
   `zai-coding-cn` (4), `qwen-token-plan*` (66), `ant-ling` (3), `baseten` (2).
2. **No dedupe against the built-in catalog.** `build_catalog` appends manifest
   models without matching ids, and `--list-models` prints the result as-is, so
   redeclaring a core model (`anthropic` ships 7, `openai` ships 1) lists it
   twice. Either declare only the missing ids or wait for host-side dedupe.
3. **One `apiKeyEnv` per provider.** Upstream providers with several credential
   variables (`amazon-bedrock`, `google-vertex`, `cloudflare-*`) are outside this
   bucket anyway, but a two-variable vendor cannot be expressed.

## Gap B — wire protocols the host does not implement

| protocol | upstream providers | entries | notes |
| --- | --- | --- | --- |
| `bedrock-converse-stream` | `amazon-bedrock` | 208 | AWS SigV4 + credential chain; largest single port |
| `google-generative-ai` | `google` (26), `opencode` (9) | 35 | Antigravity's Gemini conversion uses the Cloud Code Assist envelope |
| `google-vertex` | `google-vertex` | 17 | GCP credentials on top of a Vertex request shape |
| `azure-openai-responses` | `azure` | 47 | deployment names, endpoint config, one `openai-completions` entry |
| `mistral-conversations` | `mistral` | 34 | native chat protocol, 9-char tool-call ids |
| `pi-messages` | `radius` | 39 | gateway message protocol + dynamically refreshed catalog |
| `typesafe-system-one` | `typesafe` (1), `openrouter` (44), `vercel-ai-gateway` (27), `opencode` (2), `github-copilot` (1) | 75 | classifier API |
| `openai-decisions` | `openai` | 1 | classifier API |
| `cloudflare-workers-ai-system-one` | `cloudflare-workers-ai` | 5 | classifier API |
| `openrouter-images` | `openrouter` | 74 | image generation; host has `ImagesApi::OpenrouterImages` but **no plugin ABI slot registers an image provider** |
| Cloudflare stream wrapping | `cloudflare-ai-gateway` (63), `cloudflare-workers-ai` (20) | 83 | custom base URL/account auth wrapper over the three core protocols |

## Gap C — authentication

| missing | providers | shape |
| --- | --- | --- |
| OAuth | `github-copilot`, `kimi-coding`, `meta`, `radius`, `xai` | Device-code and browser authorization flows |
| AWS credentials | `amazon-bedrock` | credential chain, named profile, bearer token |
| GCP credentials | `google-vertex` | API key, ADC, service-account file |
| Azure configuration | `azure` | endpoint, deployment, `api-version`, key or Entra token |
| Cloudflare account scoping | `cloudflare-ai-gateway`, `cloudflare-workers-ai` | account id + gateway name folded into the base URL |
| Dynamic model filtering | `github-copilot` | catalog filtered by `availableModelIds` carried in the OAuth credential |

The extension registers five OAuth providers. `antigravity`, `openai-codex`,
and `openai` use PKCE with manual paste. `openrouter` exchanges the displayed
code for an API key. `opencode-go` checks device authorization after the user
confirms and respects the server's polling interval. `github-copilot` also
needs to exchange a GitHub token for a Copilot token and derive its API base
URL from `proxy-ep`.

Anthropic limits Claude subscription OAuth to its native apps. The host
continues to support Anthropic's API-key authentication.
[Anthropic authentication terms](https://code.claude.com/docs/en/legal-and-compliance)

## Gap D — host/ABI structural gaps

These are **pi-rust** issues, not `rpi-provider` issues. Porting the affected
providers without them means inventing per-API provider ids.

1. **One `api_style` per provider id.** `ExtensionRegistry::register_streaming_provider`
   keeps the first streaming registration for a provider id
   (`crates/rpi-extensions/src/registry.rs`), `RuntimeFactories::register` keys
   implementations by `(id, api)`
   (`crates/rpi-runtime/src/provider/factories.rs`), and `available_catalog`
   filters models to `m.api == selected_api`
   (`crates/rpi-runtime/src/provider.rs`). A vendor that ships models on several
   APIs — `fireworks` (27), `cloudflare-ai-gateway` (63), `opencode` (86),
   `github-copilot` (36), `vercel-ai-gateway` (332),
   `openrouter` (535 across four APIs) — cannot be declared faithfully today.
2. **No dynamic catalog refresh.** Upstream providers expose `getModels()` /
   `refreshModels()` and persist results; the plugin ABI only declares a static
   `models` array. Blocks `radius` and any live OpenRouter catalog.
3. **No classifier or image model type, and thinner metadata.** Upstream entries
   carry `type: chat|image|classifier`, `inputLimits`, and compat flags such as
   `supportsToolSearch`, `supportsAdditionalTools`, `supportsMidConvoSystemMessages`.
   `rpi_ai::Model` has no `type`/`inputLimits`, and
   `StreamingProtocolCompat` covers a smaller set of flags, so a faithful catalog
   import loses information.
4. **No models.dev pipeline.** Upstream generates catalogs with
   `catalog/generate.ts --strict`; this package hand-maintains `catalog.json`.
   At 1853 entries a generator (and a drift check) becomes mandatory, otherwise
   the catalog rots silently.

## Gap E — depth of the providers that do exist

- `openrouter`: 1 of 535 entries (missing 397 `openai-completions`, 20
  `anthropic-messages`, 74 images, 44 classifiers). Browser authorization uses OpenRouter's copy-code flow.
- `openai-codex`: 3 of 10 entries, and none of the upstream `compat` flags
  (`supportsOpenAIGrammarTools`, `supportsToolSearch`, `supportsAdditionalTools`).
  The README already states `compat`/`inputLimits` were not ported.
- `deepseek`: 2 of 2 entries; only the base URL differs (`api.deepseek.com` vs
  `api.deepseek.com/v1`).
- `antigravity`: no longer present upstream in 1.6.0; it is extension-only and
  should stay.
- `opencode-go` routes all 33 pinned chat models through Console's shared
  Chat Completions endpoint. Console translates across the models' native APIs.
  The extension ships a static catalog and sends `x-opencode-session` for
  routing. [OpenCode Console base URLs](https://opencode.ai/docs/console/harnesses/#base-urls)

## Suggested port order

1. **P0 — catalog batch (Gap A).** 27 ids / ~635 entries, no new protocol and no
   host change: 11 ids / 133 entries ride the SDK `completions` bridge, the rest
   need the two extra passthrough factories. Acceptance: `rpi --list-models`
   shows every provider once, `auth check` stays provider-scoped, no
   cross-provider key reuse, an offline bundle test asserts the declarations and
   that a `thinkingFormat` outside `openai`/`deepseek` never ships.
2. **P1 — auth (Gap C).** `xai`, `meta`, and `kimi-coding` device-code login.
   Check login, refresh and logout with local fixtures. Check that error messages
   exclude tokens and each provider uses its own credential.
3. **P2 — protocols (Gap B, cheap half).** `google-generative-ai` (standard
   endpoint, sharing Antigravity's event mapping but not its envelope),
   `mistral-conversations`, `azure-openai-responses`.
4. **P3 — protocols + cloud credentials.** `bedrock-converse-stream`,
   `google-vertex`. Largest surface, no shortcut around credential plumbing.
5. **Deferred until Gap D-1..D-3 land:** `radius`/`pi-messages`,
   `typesafe-system-one`, `opencode`, `cloudflare-*`, image generation, and the
   multi-API parts of providers that are otherwise ported.

## Risks and open questions

- Growing the catalog to ~600 entries needs a check on `rpi --list-models` and
  TUI selector cost, dedupe behavior, and diagnostics volume before landing.
- A future device-code flow that polls in a single `exchange` call needs to verify
  cancellation against the host's cancellable OAuth control path.
- Split provider ids (`github-copilot-anthropic`, …) would leak into
  `models.json`, credential isolation and docs. Prefer fixing Gap D-1 over
  shimming ids.
- A generated catalog must not silently drop the extension's deliberate
  deviations (DeepSeek thinking format, Antigravity project binding, Codex
  account header); those stay hand-maintained overrides.
