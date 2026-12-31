// Nahrání hotového webu (dist/) na Cloudflare Pages pod vlastní adresu – `npm run nasadit-pages`.
// Pages jsou tu kvůli jedinému: vlastní doména nebo subdoména, jejíž DNS NENÍ u Cloudflare (stačí záznam CNAME
// u stávajícího správce). Jinak stačí `npm run nasadit-cloudflare` (Workers). Nastavení v data/web.json:
//   "cloudflare": {"pages": {"projekt": "rodokmen-novakovi", "domena": "rodokmen.novakovi.cz"}}   (domena je volitelná)
// Brána cloudflare/worker.js se vloží jako dist/_worker.js a běží před každým souborem. Projekt se zakládá
// s fail_open: false – s výchozím true by se web po vyčerpání denního limitu otevřel bez hesla.
import { copyFileSync, existsSync, readFileSync, writeFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { npxSync } from "./npx.mjs";
import { skryte, soubory, soukromi, vynechane, zkontroluj } from "./soukromi.mjs";

const konec = (...t) => { console.error("CHYBA: " + t.join("\n")); process.exit(1); };
const cf = JSON.parse(readFileSync("../data/web.json", "utf8").replace(/^\uFEFF/, "")).cloudflare || {};
const { projekt, domena, ucet } = cf.pages || {};
if (!/^[a-z0-9](?:[a-z0-9-]{0,56}[a-z0-9])?$/.test(projekt || "")) {
  konec('v data/web.json chybí "cloudflare": {"pages": {"projekt": "rodokmen-novakovi"}} (malá písmena, číslice, pomlčky).');
}
if (domena && !/^([a-z0-9-]+\.)+[a-z]{2,}$/.test(domena)) konec(`cloudflare.pages.domena „${domena}“ má být adresa bez https://, např. rodokmen.novakovi.cz`);

// 1. brána a soukromí
if (!existsSync("dist/index.html")) konec("chybí dist/ – spusť `npm run nasadit-pages` celé.");
const brana = readFileSync("cloudflare/worker.js", "utf8");
const hash = brana.match(/const HASH = '([0-9a-f]{64})'/)?.[1];
if (!hash || !/OTEVRENY = false/.test(brana)) konec("brána nemá heslo ani otázku, web by byl otevřený komukoli.");
const chyby = zkontroluj();
if (chyby.length) konec("na web by šlo, co tam být nemá (web/soukromi.json):", ...chyby);

// 2. staré adresy: Cloudflare je jinak ještě dny vydává z mezipaměti
const presmerovat = Object.entries(soukromi.presmerovat || {});
for (const z of skryte) for (const d of ["img", "zdroje"]) presmerovat.push([`/${d}/${z.klic}.jpg`, `/zdroj/${z.klic}/`]);
for (const k of vynechane) presmerovat.push([`/img/${k}.jpg`, "/zapisy/"], [`/zdroje/${k}.jpg`, "/zapisy/"], [`/zdroj/${k}/`, "/zapisy/"]);
for (const [, kam] of presmerovat) if (!existsSync(`dist${kam}index.html`)) konec(`soukromi.json → presmerovat vede na neexistující stránku ${kam}`);
writeFileSync("dist/_redirects", presmerovat.flatMap(([z, kam]) => (z.endsWith(".jpg") || z.endsWith("/") ? [z] : [z, z + "/"]).map((x) => `${x} ${kam} 301`)).join("\n") + "\n");
copyFileSync("cloudflare/worker.js", "dist/_worker.js");
const vse = soubory();
if (vse.length > 20000) konec(`web má ${vse.length} souborů, Pages zdarma berou nejvýš 20 000.`);
if (process.argv.includes("--jen-pripravit")) {
  console.log(`Připraveno pro Pages: ${vse.length} souborů. Nic se nenahrálo.`);
  process.exit(0);
}

// 3. projekt na účtu
const w = npxSync(["-y", "wrangler@4", "auth", "token"], { encoding: "utf8" });
const token = (w.stdout || "").trim().split("\n").pop().trim();
if (w.status !== 0 || !/^[\w.-]{20,}$/.test(token)) konec("nejsi přihlášený ke Cloudflare: `npx -y wrangler@4 login` (souhlas v prohlížeči do 2 minut), pak znovu.");
async function api(metoda, cesta, telo) {
  const r = await fetch("https://api.cloudflare.com/client/v4" + cesta, {
    method: metoda, headers: { authorization: "Bearer " + token, "content-type": "application/json" }, body: telo && JSON.stringify(telo) });
  return { stav: r.status, ...(await r.json()) };
}
const popis = (r) => (r.errors || []).map((e) => e.message).join("; ") || `HTTP ${r.stav}`;
let id = ucet;
if (!id) {
  const r = await api("GET", "/accounts");
  if (!r.success || !r.result.length) konec("účty Cloudflare nejdou načíst: " + popis(r));
  if (r.result.length > 1) konec('máš víc účtů Cloudflare – doplň "ucet" do cloudflare.pages v data/web.json:', ...r.result.map((a) => `  ${a.id}  ${a.name}`));
  id = r.result[0].id;
}
const koren = `/accounts/${id}/pages/projects`;
let p = await api("GET", `${koren}/${projekt}`);
if (p.stav === 404) {
  const c = { fail_open: false, compatibility_date: "2026-10-01" };
  p = await api("POST", koren, { name: projekt, production_branch: "main", deployment_configs: { production: c, preview: c } });
  if (!p.success) konec("projekt se nepodařilo založit: " + popis(p));
  p = await api("GET", `${koren}/${projekt}`);
}
if (!p.success) konec("projekt nejde načíst: " + popis(p));
if (["production", "preview"].some((e) => p.result.deployment_configs?.[e]?.fail_open !== false)) {
  konec("projekt nemá zapnuté „Fail closed“ – po vyčerpání limitu by se web otevřel bez hesla.",
    "Zapni ho v dash.cloudflare.com: Workers & Pages → projekt → Settings → Runtime → Fail open / closed (Production i Preview).");
}

// 4. nahrání a doména
const n = npxSync(["-y", "wrangler@4", "pages", "deploy", "dist", "--project-name", projekt, "--branch", "main", "--commit-dirty=true", "--commit-message", "web"],
  { stdio: "inherit", env: { ...process.env, CLOUDFLARE_ACCOUNT_ID: id } });
if (n.status !== 0) konec("nahrání se nepovedlo (viz výpis výše).");
const adresy = [`https://${p.result.subdomain}`];
if (domena) {
  const d = await api("GET", `${koren}/${projekt}/domains/${domena}`);
  const r = d.success ? d : await api("POST", `${koren}/${projekt}/domains`, { name: domena });
  if (!r.success) konec(`web je nahraný, ale doménu ${domena} nejde přidat: ${popis(r)}`);
  if (r.result.status === "active") adresy.push(`https://${domena}`);
  else console.log(`\nDoména ${domena} zatím neběží (${r.result.status}). U správce DNS musí být záznam CNAME:\n  ${domena}  →  ${p.result.subdomain}\nAž bude, web se na ní objeví sám během minut až hodin.`);
}

// 5. kontrola: nová verze všude, bez hesla nic
let verze = "";
try { verze = execFileSync("git", ["log", "-1", "--format=%h"], { encoding: "utf8" }).trim(); } catch {}
const cookie = { cookie: `rodokmen=${hash}` };
const stranky = ["/", "/hledame/", "/zapisy/", "/predci/"];
for (const a of adresy) {
  let ok = 0;
  for (let i = 0; i < 24 && ok < 2; i++) {   // verze se po Cloudflare šíří desítky sekund
    const s = await Promise.all(stranky.map(async (u) => {
      try { const r = await fetch(a + u, { headers: cookie }); const t = await r.text(); return r.status === 200 && (!verze || t.includes(`verze ${verze}`)); } catch { return false; }
    }));
    ok = s.every(Boolean) ? ok + 1 : 0;
    if (ok < 2) await new Promise((r) => setTimeout(r, 5000));
  }
  if (ok < 2) konec(`${a}: nová verze se ani po dvou minutách neukázala všude. Zkus kontrolu za chvíli znovu.`);
}
const fronta = adresy.flatMap((a) => vse.filter((f) => !/_worker\.js$|_redirects$|prihlaseni\.html$/.test(f))
  .map((f) => a + "/" + f.split(/[\\/]/).slice(1).map(encodeURIComponent).join("/").replace(/index\.html$/, "")));
const celkem = fronta.length, otevrene = [];
await Promise.all(Array.from({ length: 8 }, async () => {
  for (let u; (u = fronta.pop());) {
    let stav;
    for (let i = 0; i < 3 && !stav; i++) try { const r = await fetch(u, { redirect: "manual" }); await r.arrayBuffer(); stav = r.status; } catch {}
    if (stav !== 401) otevrene.push(`${u} (${stav || "neodpovídá"})`);
  }
}));
if (otevrene.length) konec(`bez hesla se místo přihlášení ukázalo ${otevrene.length} z ${celkem} souborů:`, ...otevrene.slice(0, 20));

// 6. staré verze: na adresách <hash>.<projekt>.pages.dev zůstávají s tehdejším obsahem i tehdejším heslem
const ted = (await api("GET", `${koren}/${projekt}`)).result;
const nova = ted?.canonical_deployment?.id;
const stare = [];
for (let s = 1; nova; s++) {
  const r = await api("GET", `${koren}/${projekt}/deployments?page=${s}&per_page=25`);
  if (!r.success) konec("web je nahraný, ale seznam starých verzí nejde načíst: " + popis(r));
  stare.push(...r.result.filter((d) => d.id !== nova && d.id !== ted.latest_deployment?.id).map((d) => d.id));
  if (!r.result.length) break;
}
if (stare.length && process.argv.includes("--smazat-stare")) {
  for (const d of stare) {
    const r = await api("DELETE", `${koren}/${projekt}/deployments/${d}?force=true`);
    if (!r.success) konec(`starou verzi ${d} nejde smazat: ${popis(r)}`);
  }
  console.log(`\nSmazáno starých verzí: ${stare.length}.`);
} else if (stare.length) {
  console.log(`\nPOZOR: ${stare.length} starých verzí jde dál otevřít na vlastních adresách, s tehdejším obsahem a heslem. Po změně hesla` +
    " nebo když z webu něco zmizelo, je smaž: npm run nasadit-pages -- --smazat-stare");
} else if (!nova) console.log("\nPOZOR: nepodařilo se zjistit staré verze, zkontroluj je v administraci Cloudflare.");
console.log(`\nV pořádku: ${adresy.join(" a ")}${verze ? `, verze ${verze}` : ""}. Bez hesla se neukáže žádný z ${celkem} souborů.`);
