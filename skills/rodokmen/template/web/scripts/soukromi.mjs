// Pojistka před nahráním: v hotovém webu (dist/) nesmí být nic z web/soukromi.json → nesmi_byt_na_webu, heslo k webu
// ani skryté stránky a obrázky. Spouští ji každé nasazení (package.json); při nálezu skončí kódem 1 a nic se nenahraje.
import { existsSync, readFileSync, readdirSync, statSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import { join } from "node:path";

const cti = (f, vychozi) => (existsSync(f) ? JSON.parse(readFileSync(f, "utf8").replace(/^\uFEFF/, "")) : vychozi);
export const soukromi = cti("soukromi.json", {});
export const zapisy = cti("../data/zaznamy.json", []);
const svazky = cti("../data/svazky.json", {});
export const skryte = zapisy.filter((z) => svazky[z.svazek]?.obrazek_na_web === false ||
  (soukromi.bez_obrazku_svazky || []).some((s) => (z.svazek || "").startsWith(s)));

export function soubory(d = "dist") {
  return readdirSync(d, { recursive: true }).map((f) => join(d, f)).filter((f) => statSync(f).isFile());
}

export function zkontroluj() {
  const chyby = [];
  const zakazane = [...(soukromi.nesmi_byt_na_webu || [])];
  const hesloSoubor = "../data/heslo_webu.txt";
  const heslo = existsSync(hesloSoubor) ? readFileSync(hesloSoubor, "utf8").replace(/^\uFEFF/, "").trim() : "";
  if ((soukromi.bez_stranek || []).includes("denik") && existsSync("dist/denik")) chyby.push("dist/denik: výzkumný deník má být skrytý");
  for (const z of skryte) for (const d of ["img", "zdroje"]) {
    if (existsSync(`dist/${d}/${z.klic}.jpg`)) chyby.push(`dist/${d}/${z.klic}.jpg: obrázek na web nesmí`);
  }
  for (const f of soubory()) {
    if (/\.(jpe?g|png|webp|gif|woff2?)$/i.test(f)) continue;
    if (/[\\/]_(redirects|worker\.js)$/.test(f)) continue;   // z minulé přípravy pro Pages, návštěvníkům se nevydávají
    let b = readFileSync(f);
    if (b[0] === 0x1f && b[1] === 0x8b) b = gunzipSync(b);   // rejstřík hledání
    const t = b.toString("utf8");
    for (const z of zakazane) if (t.includes(z)) chyby.push(`${f}: „${z}“`);
    // krátké heslo (běžné slovo) by hlásilo falešně, u něj kontrola nemá smysl
    if (heslo.length >= 6 && t.includes(heslo)) chyby.push(`${f}: heslo k webu`);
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
