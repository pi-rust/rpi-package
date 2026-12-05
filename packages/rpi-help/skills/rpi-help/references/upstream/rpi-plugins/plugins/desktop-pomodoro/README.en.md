# Pomodoro Timer

[中文](README.md) · English

Keep focus and break time and completed rounds in the project. Check the same timer after reopening a session.

## Feature showcase

![Focus timer result. The timer shows the focus phase and a 25-minute duration.](screenshots/focus-en.png)

![Paused timer result. The result shows the paused focus phase and remaining time.](screenshots/pause-en.png)

![Composer draft. The composer shows /work-focus status.](screenshots/draft-en.png)

## Install and use

Use WorkrPi 0.1.37 or a newer compatible version. Import the plugin release TAR in **Settings → Integrations → Resource Catalog → Plugins**, then open a local project.

Enable `desktop-pomodoro-native` and start a new session. Run `/work-focus start 25` to begin and `/work-focus status` to read the remaining time. Use `/work-focus pause` to pause or `/work-focus reset` to reset.

[Upstream source and port scope](UPSTREAM.md)
