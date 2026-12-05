# Session Notes

[中文](README.md) · English

Export recent text messages from the current session branch as a Markdown note in the project.

## Feature showcase

![Conversation export result. The result confirms two saved messages and the project-relative path to week-note.md.](screenshots/export-note-en.png)

![Single-message export result. The result confirms one saved message and the path to latest-reply.md.](screenshots/export-latest-en.png)

![Note export draft. The composer shows /work-note week-note 4.](screenshots/draft-en.png)

## Install and use

Use WorkrPi 0.1.37 or a newer compatible version. Import the plugin release TAR in **Settings → Integrations → Resource Catalog → Plugins**, then open a local project.

Enable `desktop-notes-native`, start a new session, and complete an exchange. Select **Session Notes** or send `/work-note week-note 4` to save the four most recent exportable messages. The result shows the note's project-relative path.

[Upstream source and port scope](UPSTREAM.md)
