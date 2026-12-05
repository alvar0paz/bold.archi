import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

const projects = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/projects' }),
  schema: ({ image }) =>
    z.object({
      title: z.string(),
      year: z.number(),
      category: z.enum(['residencial', 'comercial', 'mobiliario']),
      summary: z.string(),
      area: z.string().optional(),
      // Card colour, from the project's own palette
      color: z.string(),
      ink: z.enum(['light', 'dark']).default('light'),
      // Optional until real photos are added to src/assets/projects/
      cover: image().optional(),
      featured: z.boolean().default(false),
      order: z.number().default(0),
    }),
});

export const collections = { projects };
