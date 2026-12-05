# Package catalog metadata

[`packages.json`](packages.json) is the extension discovery catalog. Each entry
keeps its stable Cargo package ID in `name` and includes bilingual card metadata:

```json
{
  "name": "rpi-acp",
  "nameZh": "rpi-acp",
  "nameEn": "rpi-acp",
  "descriptionZh": "通过 ACP 将 rpi 接入 Zed 等客户端，支持流式回复、工具交互和会话管理。",
  "descriptionEn": "Use rpi in Zed and other ACP clients, with streamed replies, tool interactions and session management.",
  "description": "Use rpi in Zed and other ACP clients, with streamed replies, tool interactions and session management."
}
```

- `name` is the machine-readable package ID; localization must not change it.
- `nameZh` / `nameEn` are display names. They currently retain the recognizable
  package ID in both languages, as in the example above.
- `descriptionZh` / `descriptionEn` are concise Chinese and English descriptions
  of implemented behavior, reviewed against each package's README.
- `description` mirrors `descriptionEn` for consumers that still read the legacy
  field. Language-aware consumers can select the localized fields, with `name`
  and `description` as compatibility fallbacks.

The default workspace installer and bundle select extensions from this catalog.
When a workspace extension declares a nonempty
`package.metadata.rpi.prebuilt.supported-targets` list in `Cargo.toml`, add its
bilingual entry here. GitHub-only release planning also reads the catalog's
`prebuilt_manifest` fields.

When adding an entry or changing its capabilities, maintain both descriptions.
Do not advertise planned behavior, sandboxing, offline operation or automatic
execution unless the package actually provides it.

`python3 .github/scripts/sync-release-catalog.py` updates release metadata but
preserves these curated names and descriptions. Run the regression checks with:

```sh
python3 -m unittest discover -s .github/scripts -p test_sync_release_catalog.py -v
```

The tests check that extensions declaring prebuilt targets have catalog entries
and that synchronization preserves the bilingual descriptions across repeated runs.

## Official catalog publication

The official directory reads this file from the repository's default branch.
It automatically lists an entry when both descriptions are present and the
matching published `<name>-v<version>` Release passes validation. That Release
must contain `rpi-extension.json` and the archives declared in it. The portal
checks the package and repository identity, plugin ABI, and archive URLs, sizes
and digests against GitHub's Release metadata. After discovery runs, confirm the
published version at `https://rpi.bigfisharc.cn/api/packages/<name>`.

See the [release workflow](../docs/github-releases.md) and the
[official submission guide](https://rpi.bigfisharc.cn/submit.html).
