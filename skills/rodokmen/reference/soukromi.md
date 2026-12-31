# Soukromí, etika a cizí služby

## Žijící lidé
- Na webu jen jméno a rok narození (`note="Žijící – údaje jen základní."`). Žádné adresy, telefony, rodná čísla,
  zdravotní údaje, rozvody, nemanželské děti u žijících či nedávno zemřelých bez souhlasu rodiny.
- Citlivé věci z nedávné minulosti (sebevraždy, věznění, nemoci) – zeptej se uživatele, jestli a jak je zmínit.
- Matriční údaje starší než lhůty jsou veřejné, ale ohleduplnost platí i pro ně (zbytečně nezesměšňovat).

## Před zveřejněním webu projdi s uživatelem
`python3 -I tools/kontrola.py` hlásí `CITLIVÉ` u textů z posledních ~100 let (sebevražda, nemoc, rozvod, dluhy, nemanželské
dítě…), které jdou na web – v poznámkách osob, ve „Co hledáme“ (`ISSUES`), u bočních příbuzných, v zajímavostech a v příběhu.
Co uživatel na webu schválí, zapiš úryvkem do `web.json` → `citlive_schvaleno` (`web.md`).
Údaje z rodinného stromu (GEDCOM) a od rodiny bývají právě takové – pro výzkum ano, na web jen se souhlasem.
1. Seznam žijících osob na webu a co o nich web říká.
2. Rodinné fotky a dokumenty – souhlasí ti, kdo jsou na nich (nebo jejich rodina)?
3. Přihlašovací otázka a odpověď (`web.json`), nebo heslo – nastavené a dost těžké?
4. Deník, dotazy na úřady, roky narození žijících, obrázky z FamilySearch – co z toho na web nechce (níže)?
5. Kontakt na webu – chce tam uživatel svůj e-mail?
Teprve pak zveřejni (`npm run nasadit-cloudflare`, kdo má web na Netlify `npm run nasadit` – viz `web.md`).

## Co na web nedávat – `web/soukromi.json`
Zeptej se na to při prvním zveřejnění a rozhodnutí zapiš sem, ne do dat (data zůstanou úplná). Všechna pole jsou volitelná:
```json
{
 "bez_stranek": ["denik", "dotazy"],
 "bez_roku_narozeni": [1, 2, 3],
 "osoby_fakta_bez": ["rozvedeni"],
 "bez_obrazku_svazky": ["fs_"],
 "nahradit": {"pribehy/novakovi.md": [["přesný text z dat", "text pro web"]]},
 "nesmi_byt_na_webu": ["3. 5. 1950"],
 "presmerovat": {"/osoba/stara-adresa": "/osoba/nova-adresa/"}
}
```
- `bez_roku_narozeni`: čísla osob; rok zmizí i z adresy stránky a z vějíře. Má-li osoba u sebe zápis o narození, export se
  zastaví: vlastní zápis přidej do `bez_zapisu`, zápis o někom jiném (křest jejího dítěte) po kontrole přidej do
  `"zapisy_jinych": {"2": ["klic_zapisu"]}` (číslo skryté osoby a klíče).
  Každý zápis o narození z posledních 110 let nebo bez data chce potvrdit také, ať je u kohokoli: `{"*": ["klic_zapisu"]}` = není
  o nikom skrytém. U zápisu, který má skrytá osoba přímo u sebe, je potřeba i potvrzení pod jejím číslem. `osoby_fakta_bez`: vynechá fakta osob s tímto textem.
- `bez_obrazku_svazky`: začátky klíčů svazků, ze kterých zápis na web smí, ale obrázek ne. U jednoho svazku totéž
  `"obrazek_na_web": false` ve `svazky.json`. **Pro FamilySearch to nastav vždy** (podmínky dovolují jen osobní použití).
- `bez_zapisu`: klíče zápisů, které na web nejdou vůbec (ani stránka, přepis a obrázek).
- `nahradit`: cesta od `data/`. Když se text v datech změní, export skončí chybou – uprav náhradu.
- `nesmi_byt_na_webu`: pojistka. Najde-li se text v hotovém webu, nasazení se zastaví. Ke každému skrytému údaji ho sem přidej.
- Překlep v názvu pole nebo souboru je chyba, ne tichý průchod. Citlivé hodnoty jsou i v tomto souboru, repozitář proto jen soukromý.

## Placené a cizí služby (MyHeritage, Ancestry, Geni, FamilySearch)
- Přihlášení, platby a předplatné řeší **jen uživatel**. Zkušební verze se po skončení automaticky platí – připomeň,
  kdy končí a kde ji zrušit.
- **Žádné hromadné procházení ani stahování.** Skutečná zkušenost: automatické stažení ~180 záznamů z MyHeritage vedlo
  k zablokování účtu „kvůli možnému zneužití“ – uprostřed placené zkušební doby. Čti jen jednotlivé záznamy,
  které jsou potřeba, tempem člověka; raději požádej uživatele o export (GEDCOM) nebo o konkrétní stránky.
- Údaje odtud jsou stav `mh` a vždy se ověřují v matrikách.

## Archivní portály
Jsou zdarma a veřejné, ale servery mají omezené síly: čti jen snímky, které opravdu potřebuješ
(`SKILL.md` → Šetrně k archivům). Citace vždy až na úroveň snímku (aby to šlo zkontrolovat).

## Data v gitu a sdílení
Projekt obsahuje osobní údaje rodiny. Když ho uživatel chce mít na GitHubu, pak **jen jako soukromé (private) repo**.
