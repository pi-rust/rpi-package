# Session Search

[中文](README.md) · English

Find saved messages on the current native session's main branch by keyword. Results include a match count and excerpts.

## Feature showcase

![Session search results. The result contains two hits and excerpts from the user and assistant messages.](screenshots/search-results-en.png)

![Refined search result. The result contains one hit with the requested keyword.](screenshots/narrow-search-en.png)

![Search command draft. The composer shows /work-search.](screenshots/draft-en.png)

## Install and use

Use WorkrPi 0.1.37 or a newer compatible version. Import the plugin release TAR in **Settings → Integrations → Resource Catalog → Plugins**, then open a local project.

Enable `desktop-session-search-native` and start a new session. Complete an exchange that mentions releases. Select **Session Search**, enter your keyword, and send it, or run `/work-search release` when the conversation contains that word.

[Upstream source and port scope](UPSTREAM.md)
