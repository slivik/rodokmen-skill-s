// Příběhy z data/pribeh.md a data/pribehy/*.md (soubory do generated/pribehy/ dává tools/export_web.py).
import { lines } from './data.js';

const soubory = import.meta.glob('../generated/pribehy/*.md', { eager: true });
export const pribehy = Object.entries(soubory)
  .map(([cesta, m]) => {
    const slug = cesta.split('/').pop().replace(/\.md$/, '');
    return { slug, Content: m.Content, title: m.frontmatter.title, lead: m.frontmatter.lead, line: lines[slug], url: `/pribehy/${slug}/` };
  })
  .sort((a, b) => (a.line?.k ?? 99) - (b.line?.k ?? 99));
if (pribehy.length === 1) pribehy[0].url = '/pribehy/';   // jediný příběh je rovnou na /pribehy/, bez rozcestníku
export const pribehRodu = (slug) => pribehy.find((p) => p.slug === slug);
