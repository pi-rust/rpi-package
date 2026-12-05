# Review Workbench

[中文](README.md) · English

Draft a code review plan in a WorkrPi session or display a checklist using the native extension.

## Feature showcase

![Native code review checklist. The composer notice shows the title and four complete checklist items.](screenshots/review-checklist-en.png)

![Review plan draft. The draft asks for expected behavior, edge cases, and regression tests.](screenshots/review-draft-en.png)

![Review template in the slash menu. The menu shows the review plan template and the composer shows /review-plan.](screenshots/review-menu-en.png)

## Install and use

Use WorkrPi 0.1.38 or a newer compatible version. Open **Settings → Integrations → Resource Catalog → Plugins** and import the Review Workbench release TAR. The local rpi node must be ready.

- Select `/review-plan` in the composer to draft a request covering expected behavior, edge cases, and regression tests. Add details of the changes under review.
- In the local project's resource settings, enable the review package, skill, and `review-workbench-extension-0-1-2` as needed. Run `/review-checklist` in a session with the extension loaded.

[Repository releases](https://github.com/pi-rust/rpi-plugins/releases)
