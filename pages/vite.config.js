import { fileURLToPath } from 'node:url';
import { defineConfig } from 'vitest/config';
import react from '@vitejs/plugin-react';

const path = (to) => fileURLToPath(new URL(to, import.meta.url));

export default defineConfig({
  // Relative, so the site works under https://<owner>.github.io/<repo>/.
  base: './',
  plugins: [react()],
  resolve: {
    // The desktop's own components and styles, so the site never drifts from the app.
    alias: { '@app': path('../packages/desktop/src/penzo_desktop/ui/src') },
    // One React, from this folder, for the site and the shared components.
    dedupe: ['react', 'react-dom'],
  },
  server: { fs: { allow: [path('..')] } },
  build: {
    rollupOptions: {
      input: {
        main: path('index.html'),
        privacy: path('privacy.html'),
        terms: path('terms.html'),
      },
    },
  },
  test: { environment: 'jsdom', include: ['src/**/*.test.{js,jsx}'] },
});
