# bold.archi

Portfolio site for **Bold Architects** (Arq. María Elisa Robles, Quito, Ecuador).

Design direction: **C · Material** (her own palette: sage, oxblood, wood, cream; chunky rounded display type),
with a kinetic **BOLD ribbon** in the hero only.

## Stack

- [Astro](https://astro.build): static HTML by default, almost no JS shipped. Good for an image-heavy portfolio.
- `astro:assets` makes responsive, compressed images from the photos.
- Content collections: each project is one Markdown file in `src/content/projects/`.
- Plain CSS with custom properties (`src/styles/tokens.css`), no UI framework.
- Self-hosted fonts via Fontsource: Bagel Fat One, DM Sans, Unbounded.

## Commands

| Command           | What it does                         |
| ----------------- | ------------------------------------ |
| `npm install`     | Install dependencies                 |
| `npm run dev`     | Dev server at `localhost:4321`       |
| `npm run build`   | Build the static site into `dist/`   |
| `npm run preview` | Serve the built site locally         |
| `npm run check`   | Type-check `.astro` files            |

## Structure

```
src/
  components/   Header, Footer, RibbonHero, ProjectCard
  content/projects/   one .md per project (title, year, color, cover…)
  layouts/Base.astro
  pages/        index.astro, proyectos/[slug].astro
  styles/       tokens.css (palette, fonts), global.css
  assets/projects/    project photos (add here, then set `cover:` in the .md)
```

## Adding a project

1. Put the photo in `src/assets/projects/`, e.g. `canalla-bar.jpg`.
2. Create `src/content/projects/<slug>.md` (copy an existing one) and set
   `cover: ../../assets/projects/canalla-bar.jpg`.

## TODO

- Project photos and the portrait (placeholders are shown until then).
- Real contact details in `src/components/Footer.astro`.
- Domain in `astro.config.mjs` and hosting setup.
