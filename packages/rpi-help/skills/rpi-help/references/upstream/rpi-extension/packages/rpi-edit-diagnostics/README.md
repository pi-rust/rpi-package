# rpi-edit-diagnostics

[简体中文](README.zh-CN.md)

A diagnosing `edit` tool. Matching is not relaxed: an `oldText` must be present
verbatim, or match after upstream Pi's normalization layer (trailing whitespace,
typographic quotes, dashes and spaces) — nothing else. When that fails, the tool
does not pick a likely region and change it. It answers like a compiler: the
line numbers of the closest real text, what exactly differs, and that text
verbatim so the next attempt can copy it. `replaceAll: true` is the one explicit
way to broaden an edit.

The package registers a tool named `edit`, which shadows the built-in one (the
host resolves an extension tool before a same-named built-in), so installing it
replaces the matching behavior and the failure reports of `edit` while the tool
name, the schema shape and the `oldText`/`newText`/`replaceAll` fields stay the
same.

## `edit` input and boundaries

Read the existing UTF-8 file before calling; this tool writes immediately on
success, with no preview/dry-run mode or syntax/type checking. It cannot create
a missing file or directories and requires read/write access plus directory
permissions for temporary-file replacement.

| Parameter | Required/default | Contract |
| --- | --- | --- |
| `path` | Required, no default | Non-empty path to one existing UTF-8 file. Relative paths use host `__rpi.cwd`, or the plugin process directory when absent; absolute paths follow platform rules. |
| `edits` | Required, no default | Non-empty array of replacements. All use one original snapshot; merge nearby changes and never overlap resolved spans. |
| `edits[].oldText` | Required, no default | Non-empty text copied from a read, preserving whitespace but excluding display line numbers/truncation markers. Must resolve uniquely unless `replaceAll` is true. |
| `edits[].newText` | Required, no default | Literal replacement; `""` deletes. Each edit must change at least one resolved span, otherwise the call fails as a no-op. No regex expansion or automatic formatting. |
| `edits[].replaceAll` | Optional, `false` | Explicitly replace every non-overlapping occurrence in the selected matching view, rather than requiring uniqueness. Does not permit overlap with other edits or relax matching. |

Exact matches take precedence. Normalized equivalents are considered only when
there is **no exact match** for that edit, even with `replaceAll: true`; that flag
is not a request to replace both exact and normalized-equivalent occurrences.
Newlines in input are normalized and restored to the file's detected LF/CRLF
style (first newline wins; LF when there is no newline, not majority counting).
Normalization can rebuild a whole matched line when character mappings
cannot be preserved (see below).

The schema advertises the canonical array shape. For compatibility the parser
also accepts a single edit object, a JSON-encoded array/object in `edits`, and
legacy top-level `oldText`/`newText`/`replaceAll` (appended to any `edits`). Prefer
the canonical form; these compatibility forms do not make its required fields
optional. Unknown top-level keys remain allowed for host `__rpi` injection.

Matching/validation failures do not write the file. This does **not** promise
rollback for an IO failure during a non-atomic hard-link write; see the file
and concurrency limits below. Cancellation is checked before execution, not
inside the synchronous read/match/write pipeline. Bracket warnings are only
net-character-balance observations, not a parser or proof that code is valid.

## Matching contract

- Each `edits[].oldText` is matched against the **original** file snapshot, never
  incrementally after earlier edits, and is spliced only if every edit resolves.
- Exact text first; then `normalize_for_fuzzy_match` (NFKC plus per-line
  trailing-whitespace trim and typographic quotes/dashes/spaces) on both sides.
  Only the bytes an edit matched are replaced: a normalized match is mapped back
  onto the original bytes, so the rest of its line and every other edit's line
  stay byte-identical. A match that starts or ends inside one character's NFKC
  expansion (half of `ﬁ`) rewrites its own lines from the normalized text.
  Different indentation, different escapes, or a different middle line are *not*
  tolerated and are reported as such.
- An `oldText` that occurs more than once is never resolved by guessing an
  occurrence; set `replaceAll: true` to change all of them.
- Every failing edit is reported in one round trip and the file is left
  byte-identical. An edit whose resolved replacements all leave the original
  bytes unchanged is a no-op failure, even when submitted alongside real edits.
- A successful edit appends a `note:` when its `oldText` only matched after
  normalization (so the model knows its text was not literal), and a `warning:`
  when the replacement changes the net `{}`/`()`/`[]` balance of that edit.

## Failure report

This is the exact output of the package's
`indentation_only_difference_is_reported_with_lines_and_help_text` test:

```text
error: edits[0].oldText not found in f.rs
  --> lines 1-3 are the closest match: only indentation differs (file uses 8 spaces, oldText 4 spaces)
  differing lines:
      2 - oldText:       let x = 1;
      2 + file:              let x = 1;
  help: this is the text at lines 1-3 (the "| " prefix is not part of it); use it as oldText:
  | fn a() {
  |         let x = 1;
  | }
```

A candidate region longer than 30 lines is reported by line range so you can
read it directly. Ambiguity diagnostics list up to eight distinct line numbers,
with a count for repeated matches on the same line and a summary for additional
lines. This example shows three matches on one line.

```text
error: edits[0].oldText occurs 3 times in edit.txt (line 1 (3 times))
  help: include the surrounding lines that distinguish the intended occurrence, or set replaceAll: true to change every occurrence
```

## Success report

```text
Successfully replaced 1 block(s) in src/a.rs.
note: edits[0] matched after normalizing trailing whitespace/quotes (line 1)
warning: edits[0] changes brace balance by -1 '}' (lines 1-2)
```

The tool result details also carry the display diff, the unified patch and
`first_changed_line`.

## Files

A leading BOM is preserved; line endings are normalized to the detected style
(CRLF or LF according to the first newline, LF if none), and the new content is
written to a temporary file in the same directory that is
renamed over the target, so an interrupted write cannot truncate a file. Links
behave as with the built-in edit: a symlink is followed and its target replaced,
the link itself left in place; a file with other hard links is rewritten in
place (not atomically), so every link sees the change. On Windows the link count
is not available on stable Rust, so a hard-linked file is replaced and its other
links keep the old content. A relative `path` is resolved against the
host-injected `__rpi.cwd`, falling back to the process working directory; an
absolute path follows the platform's rules (on Windows it needs a drive or UNC
prefix). Unknown argument keys are ignored.

Concurrent calls in this process serialize the entire read/match/write operation
by canonical target path (including symlink aliases). Immediately before rename
or in-place writing, the original bytes are checked again; if they changed, the
edit fails without writing and asks the caller to read again before retrying.
This optimistic check is not a cross-process atomic compare-and-swap: an external
writer can still race the final check and write, and different hard-link paths
do not share an in-process lock.

Atomic replacement preserves only permissions; it does not copy the original
ownership, ACLs, extended attributes, or platform-specific security metadata.
These may therefore change or be lost. The in-place path for
hard links keeps the existing inode and its metadata instead (subject to the
Windows limitation above).

## Installation

```text
rpi install rpi-edit-diagnostics
```

From a checkout, build the cdylib and place it in the extension directory. The
copy command below uses the Linux library name.

```text
cargo build -p rpi-edit-diagnostics --release
cp target/release/librpi_edit_diagnostics.so ~/.rpi/agent/extensions/
```

`rpi --verbose` reports plugins it failed to load. Once it is loaded, a
deliberately failing edit — an `oldText` whose indentation differs from the file
— answers with the report shown above instead of a plain "not found"; that is
the cheapest way to confirm the extension is shadowing the built-in tool.

## Verification

```sh
cargo test -p rpi-edit-diagnostics
```

The package tests cover copyable diagnostics, multi-edit matching, CRLF and BOM
preservation, and concurrent writes with stale-snapshot rejection. See the
[tool tests](src/tests.rs) and [diagnostics](src/edit_diagnostics.rs).

## Attribution

The applying, diagnostics and diff code is copied from `rpi` (the
`--fork`/`aia` line, `v0.9.4-aia.2`) — `crates/rpi-tools/src/tools/{edit_apply,edit_diagnostics,edit_diff,edit}.rs`
— MIT, (c) 2026 pi-rust contributors. The candidate finder in `src/semantic_edit/`
is a port of [`pi-semantic-edit`](https://github.com/k3-2o/pi-semantic-edit) by
K2 (MIT, (c) 2026 K2), used only to suggest the regions a failure report quotes.
The license texts are reproduced in [NOTICE](NOTICE).
