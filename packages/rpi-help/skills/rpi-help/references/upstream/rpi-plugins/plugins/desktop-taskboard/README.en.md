# Task Board

[中文](README.md) · English

Track project tasks in To Do, In Progress, Ready for Review, and Done. Each project card has a stable number.

## Feature showcase

![Board and task cards. The board shows the four column counts and one row each in To Do and In Progress.](screenshots/board-en.png)

![New task result. The result shows newly added task #1 and its title.](screenshots/add-task-en.png)

![Composer draft. The composer shows /work-tasks list.](screenshots/draft-en.png)

## Install and use

Use WorkrPi 0.1.37 or a newer compatible version. Import the plugin release TAR in **Settings → Integrations → Resource Catalog → Plugins**, then open a local project.

Enable `desktop-taskboard-native` and start a new session. Run `/work-tasks add Verify the release version` to create a card and `/work-tasks list` to inspect the four columns. Use `/work-tasks move 1 doing` to move the card and `/work-tasks show 1` to inspect it.

[Upstream source and port scope](UPSTREAM.md)
