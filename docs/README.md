# Documentation

Technical documentation for this project lives in this folder. The top-level [README](../README.md) is for users.

- [Development](development.md): layout, tooling, CI and releasing.
- [Architecture](architecture.md): packages and workflows.
- [Desktop architecture](../packages/desktop/docs/architecture.md): the window, local server and UI.
- [Desktop development](../packages/desktop/docs/development.md): setting up, running and testing the app.
- [Desktop installer](../packages/desktop/docs/installer.md): building the Windows app and its setup.
- [Testing](../packages/core/docs/testing.md): test layout, running tests and parallel runs.
- [Packaging](../packages/core/docs/packaging.md): how the core wheel is built and released.
- [Security](../packages/core/docs/security.md): how passwords and local data are protected.

## Packages

| Package | Documents |
| --- | --- |
| `penzo` | [Python guide](../packages/core/docs/guides/python.md), [architecture](../packages/core/docs/architecture.md) |
| `penzo-cli` | [Guide](../packages/cli/docs/guides/cli.md), [architecture](../packages/cli/docs/architecture.md), [development](../packages/cli/docs/development.md) |
| `penzo-api` | [Architecture](../packages/api/docs/architecture.md), [development](../packages/api/docs/development.md), [OpenAPI contract](../packages/api/docs/openapi.json) |
| `penzo-desktop` | [Packaging](../packages/desktop/docs/packaging.md), [security](../packages/desktop/docs/security.md), [testing](../packages/desktop/docs/testing.md) |
