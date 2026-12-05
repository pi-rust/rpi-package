# Session Cost

[中文](README.md) · English

Summarize recorded requests, input and output tokens, and costs on the current native session branch.

## Feature showcase

![Usage and cost after two calls. The result shows two calls, input and output counts, and recorded cost in USD.](screenshots/cost-breakdown-en.png)

![Usage and cost after one call. The result shows one call and its recorded usage and cost.](screenshots/single-call-en.png)

![Cost check draft. The composer shows /work-cost status.](screenshots/draft-en.png)

## Install and use

Use WorkrPi 0.1.37 or a newer compatible version. Import the plugin release TAR in **Settings → Integrations → Resource Catalog → Plugins**, then open a local project.

Enable `desktop-cost-meter-native` and start a new session. Complete an exchange, then select **Session Cost** in the composer or run `/work-cost status`. The total uses cost entries already saved with the session.

[Upstream source and port scope](UPSTREAM.md)
