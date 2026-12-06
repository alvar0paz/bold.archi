import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

// Project text in both languages. Sheets are academic and in the third person.
const copy = z.object({
  kind: z.string(),
  index: z.string(),
  description: z.string().optional(),
  program: z.string().optional(),
  location: z.string().optional(),
  dimensions: z.string().optional(),
  scope: z.string().optional(),
});

const projects = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/projects' }),
  schema: z.object({
    title: z.string(),
    // The single word set huge on the sheet
    name: z.string(),
    sheet: z.number(),
    year: z.number(),
    featured: z.boolean().default(false),
    // Sheet composition on wide screens: canalla | ilalo | tapia
    layout: z.enum(['canalla', 'ilalo', 'tapia']).optional(),
    // Fragment names in src/generated/ (made by tools/drawings/export.py)
    plan: z.string().optional(),
    footprint: z.string(),
    accent: z.enum(['red', 'ink']).default('ink'),
    area: z.string().optional(),
    es: copy,
    en: copy,
    // Photos live in src/assets/projects/<file>. A missing file shows a placeholder.
    // `view` is the numbered viewpoint drawn on the plan.
    photos: z
      .array(z.object({ view: z.number(), file: z.string(), es: z.string(), en: z.string() }))
      .default([]),
  }),
});

export const collections = { projects };
