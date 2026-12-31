// Pojistka před nahráním: v hotovém webu (dist/) nesmí být nic z web/soukromi.json → nesmi_byt_na_webu, heslo k webu
// ani skryté stránky a obrázky. Spouští ji každé nasazení (package.json); při nálezu skončí kódem 1 a nic se nenahraje.
import { existsSync, readFileSync, readdirSync, statSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import { join } from "node:path";

const cti = (f, vychozi) => (existsSync(f) ? JSON.parse(readFileSync(f, "utf8").replace(/^\uFEFF/, "")) : vychozi);
export const soukromi = cti("soukromi.json", {});
export const zapisy = cti("../data/zaznamy.json", []);
const svazky = cti("../data/svazky.json", {});
export const skryte = zapisy.filter((z) => !(soukromi.bez_zapisu || []).includes(z.klic)).filter((z) => svazky[z.svazek]?.obrazek_na_web === false ||
  (soukromi.bez_obrazku_svazky || []).some((s) => (z.svazek || "").startsWith(s)));

export const vynechane = soukromi.bez_zapisu || [];   // zápisy, které na webu nejsou vůbec

export function soubory(d = "dist") {
  return readdirSync(d, { recursive: true }).map((f) => join(d, f)).filter((f) => statSync(f).isFile());
}

// Tentýž text může být na webu jinak zapsaný: entity a značky v HTML, \u… v JSON, pevné mezery, uvozovky a pomlčky z Markdownu.
const srovnej = (t) => t.normalize("NFC").replace(/[\u00a0\u202f\u2009]/g, " ").replace(/[„“”«»]/g, '"').replace(/[‚‘’]/g, "'")
  .replace(/[–—‑]/g, "-").replace(/…/g, "...").replace(/\s+/g, " ");
const ENTITY = { amp: "&", lt: "<", gt: ">", quot: '"', apos: "'", nbsp: " ", ndash: "–", mdash: "—", hellip: "…", bdquo: "„", ldquo: "“", rdquo: "”" };
const rozkoduj = (t) => t.replace(/\\u([0-9a-f]{4})/gi, (_, h) => String.fromCharCode(parseInt(h, 16))).replace(/\\(["'/])/g, "$1")
  .replace(/&#x([0-9a-f]{1,6});|&#(\d{1,7});|&(\w+);/gi, (c, h, d, n) => {
    const kod = h ? parseInt(h, 16) : +d;
    return n ? ENTITY[n] ?? c : kod <= 0x10ffff ? String.fromCodePoint(kod) : c;
  });
const podoby = (t) => {
  const r = rozkoduj(t);
  return [t, srovnej(r), srovnej(r.replace(/<[^>]*>/g, "")), srovnej(r.replace(/<[^>]*>/g, " "))];
};

export function zkontroluj() {
  const chyby = [];
  const zakazane = [...(soukromi.nesmi_byt_na_webu || [])];
  const hesloSoubor = "../data/heslo_webu.txt";
  const heslo = existsSync(hesloSoubor) ? readFileSync(hesloSoubor, "utf8").replace(/^\uFEFF/, "").trim() : "";
  if ((soukromi.bez_stranek || []).includes("denik") && existsSync("dist/denik")) chyby.push("dist/denik: výzkumný deník má být skrytý (po aktualizaci z 0.13.1 smaž web/src/pages/denik.astro)");
  for (const k of vynechane) for (const f of [`dist/img/${k}.jpg`, `dist/zdroje/${k}.jpg`, `dist/zdroj/${k}`]) {
    if (existsSync(f)) chyby.push(`${f}: zápis na web nesmí`);
  }
  for (const z of skryte) for (const d of ["img", "zdroje"]) {
    if (existsSync(`dist/${d}/${z.klic}.jpg`)) chyby.push(`dist/${d}/${z.klic}.jpg: obrázek na web nesmí`);
  }
  for (const f of soubory()) {
    if (/\.(jpe?g|png|webp|gif|woff2?)$/i.test(f)) continue;
    if (/[\\/]_(redirects|worker\.js)$/.test(f)) continue;   // z minulé přípravy pro Pages, návštěvníkům se nevydávají
    let b = readFileSync(f);
    if (b[0] === 0x1f && b[1] === 0x8b) b = gunzipSync(b);   // rejstřík hledání
    const verze = podoby(b.toString("utf8"));
    const obsahuje = (z) => verze.some((t) => t.includes(z) || t.includes(srovnej(z)));
    for (const z of zakazane) if (z.trim() && obsahuje(z)) chyby.push(`${f}: „${z}“`);
    // krátké heslo (běžné slovo) by hlásilo falešně, u něj kontrola nemá smysl
    if (heslo.length >= 6 && obsahuje(heslo)) chyby.push(`${f}: heslo k webu`);
  }
  return chyby;
}

if (process.argv[1]?.endsWith("soukromi.mjs")) {
  const chyby = zkontroluj();
  if (chyby.length) {
    console.error("CHYBA: na web by šlo, co tam být nemá (web/soukromi.json):\n" + chyby.join("\n"));
    process.exit(1);
  }
  console.log("Soukromí: v pořádku.");
}
