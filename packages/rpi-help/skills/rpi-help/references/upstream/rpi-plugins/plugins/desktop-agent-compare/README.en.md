# Compare Replies

[中文](README.md) · English

Give the current model one task and two sets of instructions. The plugin runs both variants independently and displays the two responses in the tool result.

## Feature showcase

![Both completed responses. Both complete versioned replies are visible.](screenshots/compare-results-en.png)

![Inputs for the two runs. The tool shows task, variantA, and variantB separately.](screenshots/compare-inputs-en.png)

![Comparison draft. The draft describes the work_compare_replies operation.](screenshots/draft-en.png)

## Install and use

Use WorkrPi 0.1.37 or a newer compatible version. Import the plugin release TAR in **Settings → Integrations → Resource Catalog → Plugins**, then open a local project.

Enable `desktop-agent-compare-native` and start a new session. Select **Compare Replies** in the composer, enter the shared task and both sets of instructions, and send it. For example, ask what a Git branch is, with a one-sentence definition for A and a collaboration example for B.

Use a model that supports tool calls. Each variant makes its own call to the current model.

[Upstream source and port scope](UPSTREAM.md)
