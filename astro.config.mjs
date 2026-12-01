// @ts-check
import { defineConfig } from 'astro/config';

// https://astro.build/config
export default defineConfig({
  site: 'https://thienhoang.dev',
  prefetch: { prefetchAll: true },
  devToolbar: { enabled: false },
  // Inline CSS so first paint doesn't wait on stylesheet requests.
  build: { inlineStylesheets: 'always' },
  // The four restaurant tools now live on one page.
  redirects: {
    '/projects/restaurant-pos': '/projects/cafe-mochi-platform',
    '/projects/mo-payroll': '/projects/cafe-mochi-platform',
    '/projects/hours-calculator': '/projects/cafe-mochi-platform',
    '/projects/cafe-mochi-tips': '/projects/cafe-mochi-platform',
    '/projects/gmail-cleaner': '/projects',
  },
});
