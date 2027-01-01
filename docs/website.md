# GitHub Pages

`pages/` holds the GitHub Pages site, a small Vite and React app that reuses the desktop app's
tokens, styles, icons and plan tables through the `@app` alias, so the two look the same.

```console
cd pages
npm ci
npm run dev
npm test
```

The `Pages` workflow (`.github/workflows/feed.yml`) publishes GitHub Pages and the update feed
together. In the repository settings, Pages must use **GitHub Actions** as its source.

- The comparison comes from `pages/plans.json`; see the desktop development guide.
- Screenshots are in `pages/public/screenshots` as `<name>-light.png` and `<name>-dark.png`,
  1280 × 800, taken from `penzo-desktop --demo data` with made-up data.
- `PrivacyPage.jsx` and `TermsPage.jsx` must be updated when what Penzo sends over the network changes.
