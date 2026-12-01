import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

const projects = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/projects' }),
  schema: ({ image }) =>
    z.object({
      title: z.string(),
      tagline: z.string(),
      year: z.string(),
      role: z.string(),
      stack: z.array(z.string()),
      kind: z.enum(['work', 'side', 'game']),
      /** Filter groups on the projects page. */
      areas: z.array(z.enum(['software', 'ml', 'quant', 'games'])).default([]),
      order: z.number().default(99),
      featured: z.boolean().default(false),
      /** One-line result shown on cards, e.g. "Runs the front of house every night". */
      impact: z.string().optional(),
      /** Screenshot shown on the card and at the top of the project page. */
      cover: image().optional(),
      coverAlt: z.string().optional(),
      /** Optional card-only image (home and projects grid); falls back to cover. */
      cardImage: image().optional(),
      /** Caption shown under the cover on the project page. */
      coverCaption: z.string().optional(),
      /** Demo video: a YouTube, Loom, or Vimeo link, or a file in /public like "/videos/pos.mp4". */
      demo: z.string().optional(),
      /** Extra screenshots shown below the write-up. Add a caption with { src, caption }. */
      gallery: z
        .array(z.union([image(), z.object({ src: image(), caption: z.string().optional() })]))
        .default([]),
      /** Playable build, e.g. "/games/animal-kingdom/". */
      play: z.string().optional(),
      link: z.string().url().optional(),
      repo: z.string().url().optional(),
      /** Write-up as a PDF in /public, e.g. "/papers/study.pdf". */
      paper: z.string().optional(),
      credits: z.string().optional(),
    }),
});

const experience = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/experience' }),
  schema: z.object({
    role: z.string(),
    org: z.string(),
    location: z.string(),
    start: z.string(),
    end: z.string().default('Present'),
    order: z.number(),
    current: z.boolean().default(false),
    tags: z.array(z.string()).default([]),
  }),
});

const poems = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/poems' }),
  // The body is the plain text (for screen readers, search, and read-aloud).
  // `page` is an image of the poem exactly as designed: colors, spacing, erasure.
  schema: ({ image }) =>
    z.object({
      title: z.string(),
      date: z.string(),
      sample: z.boolean().default(false),
      order: z.number().default(99),
      page: image().optional(),
      art: image().optional(),
    }),
});

const music = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/music' }),
  schema: z.object({
    title: z.string(),
    date: z.string(),
    mood: z.string().default(''),
    artist: z.string().default('Thien Hoang'),
    // Path under /public (e.g. "/music/song.mp3"). Without it, the player
    // synthesizes a generative sketch from `seed`, `key`, and `bpm`.
    audio: z.string().optional(),
    /** Running time shown on the music page, e.g. "3:26". */
    length: z.string().optional(),
    embed: z.string().url().optional(),
    seed: z.number().default(1),
    key: z.enum(['C', 'D', 'E', 'F', 'G', 'A', 'B']).default('C'),
    bpm: z.number().default(72),
    sample: z.boolean().default(false),
    order: z.number().default(99),
  }),
});

export const collections = { projects, experience, poems, music };
