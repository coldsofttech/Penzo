## What does this change?

<!-- Briefly describe the change and why it is needed. -->

## Which part is affected?

- [ ] Core package (`packages/core`)
- [ ] Command line package (`packages/cli`)
- [ ] API package (`packages/api`)
- [ ] Add-on API package (`packages/addon-api`)
- [ ] Desktop package (`packages/desktop`)
- [ ] Repository, workflows or docs (everything outside `packages/`)

## Related issues

<!-- e.g. Closes #123 -->

## Checklist

- [ ] The change is focused on one thing
- [ ] The `[Unreleased]` section of `CHANGELOG.md` has a short entry
- [ ] Package changes: that package's `CHANGELOG.md` is updated too
- [ ] README or docs are updated if behavior changed
- [ ] No secrets or personal data are included
- [ ] API changes: `docs/openapi.json` is regenerated and `docs/api.md` is updated
- [ ] UI changes: `npm run lint`, `npm test` and `npm run build` pass in `packages/desktop/src/penzo_desktop/ui`
- [ ] Workflow changes: `actionlint` passes
