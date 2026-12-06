// Contact details. Keep the WhatsApp number out of the repo until Elisa confirms it.
// Set PUBLIC_WHATSAPP (digits only, with country code, e.g. 5939XXXXXXXX) in the host's environment.
export const instagram = 'https://www.instagram.com/boldarchitects.ec/';
export const instagramHandle = '@boldarchitects.ec';
export const tnkoo = 'https://inmobiliaria.tnkoo.com';

const wa = (import.meta.env.PUBLIC_WHATSAPP ?? '').replace(/\D/g, '');
export const whatsapp = (text = '') =>
  wa ? `https://wa.me/${wa}${text ? `?text=${encodeURIComponent(text)}` : ''}` : '#contacto';

export const paths = {
  es: { home: '/', project: (slug: string) => `/proyectos/${slug}/` },
  en: { home: '/en/', project: (slug: string) => `/en/projects/${slug}/` },
} as const;
