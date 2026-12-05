# Git Status

[中文](README.md) · English

Inspect the current project's Git branch, working tree, staged changes, and recent commits in a WorkrPi session.

## Feature showcase

![Branch and working tree. The result shows main and the actual untracked files.](screenshots/worktree-en.png)

![Git commit summary. The commit hash and message are visible.](screenshots/history-en.png)

![Composer draft. The composer shows /work-git status.](screenshots/draft-en.png)

## Install and use

Use WorkrPi 0.1.37 or a newer compatible version. Import the plugin release TAR in **Settings → Integrations → Resource Catalog → Plugins**, then open a local project.

Enable `desktop-git-native` in a Git project's session resources and start a new session. Select **Git Status** and send the draft, or run `/work-git status`. Use `/work-git log`, `/work-git diff`, or `/work-git staged` for other views. All Git operations are read-only.

[Upstream source and port scope](UPSTREAM.md)
