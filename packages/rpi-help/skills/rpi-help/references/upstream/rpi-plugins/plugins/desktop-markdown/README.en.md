# Markdown Files

[中文](README.md) · English

Read a Markdown file's line count and outline in a session, or create a file and edit it from the WorkrPi file panel.

## Feature showcase

![Project README outline. The result shows the filename, line count, and headings.](screenshots/outline-en.png)

![File creation result. The result reports that release-notes.md was created.](screenshots/create-file-en.png)

![Composer draft. The composer shows /work-markdown show README.md.](screenshots/draft-en.png)

## Install and use

Use WorkrPi 0.1.37 or a newer compatible version. Import the plugin release TAR in **Settings → Integrations → Resource Catalog → Plugins**, then open a local project.

Enable `desktop-markdown-native` and start a new session. Select **Markdown Files** to draft `/work-markdown show README.md`, or supply a different project-relative path. Use `/work-markdown new {"path":"note.md","text":"# Release notes"}` to create a file.

[Upstream source and port scope](UPSTREAM.md)
