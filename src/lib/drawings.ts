// Drawing fragments written by tools/drawings/export.py.
const plans = import.meta.glob('../generated/plans/*.html', { query: '?raw', import: 'default', eager: true }) as Record<string, string>;
const footprints = import.meta.glob('../generated/footprints/*.svg', { query: '?raw', import: 'default', eager: true }) as Record<string, string>;
const footers = import.meta.glob('../generated/footer*.html', { query: '?raw', import: 'default', eager: true }) as Record<string, string>;
export { default as sizes } from '../generated/sizes.json';

export const plan = (key: string, lang: 'es' | 'en') => plans[`../generated/plans/${key}.${lang}.html`];
export const footprint = (key: string) => footprints[`../generated/footprints/${key}.svg`];
export const footerScene = (lang: 'es' | 'en', phone = false) =>
  footers[`../generated/footer${phone ? '-m' : ''}.${lang}.html`];

// Project photos: drop files into src/assets/projects/. Missing files show a placeholder.
const photos = import.meta.glob<{ default: ImageMetadata }>('../assets/projects/*.{jpg,jpeg,png,webp,avif}', { eager: true });
export const photo = (file: string) => photos[`../assets/projects/${file}`]?.default;
const people = import.meta.glob<{ default: ImageMetadata }>('../assets/studio/*.{jpg,jpeg,png,webp,avif}', { eager: true });
export const portrait = Object.values(people)[0]?.default;
