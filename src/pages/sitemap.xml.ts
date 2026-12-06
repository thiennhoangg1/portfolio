// Minimal sitemap: every static page plus one entry per project.
import type { APIRoute } from 'astro';
import { getCollection } from 'astro:content';

const pages = ['/', '/about', '/experience', '/projects', '/resume', '/music', '/poetry', /* GALLERY HIDDEN: '/gallery', */ '/lab'];

export const GET: APIRoute = async ({ site }) => {
  const projects = await getCollection('projects');
  const urls = [...pages, ...projects.map((p) => `/projects/${p.id}`)].map((p) => new URL(p, site).href);
  const body = `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls
    .map((u) => `  <url><loc>${u}</loc></url>`)
    .join('\n')}\n</urlset>\n`;
  return new Response(body, { headers: { 'Content-Type': 'application/xml' } });
};
