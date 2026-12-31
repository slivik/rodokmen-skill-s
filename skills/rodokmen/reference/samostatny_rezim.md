# Kola a samostatný režim

Postup vyzkoušený na 64 kolech za sebou (ZA Opava, MZA Brno a FamilySearch, prosinec 2026): pár snímků, zápis, pauza
a znovu. Platí pro **každý archiv nebo
portál, který se čte v prohlížeči uživatele** (Claude in Chrome), i pro ten, který v `portaly.md` ještě není – v `kolo.py` ho zadej
adresou webu. Zvláštnosti jednotlivých archivů jsou v `portaly.md`. Jeden pokyn „pokračuj“ = jedno kolo;
samostatný režim = kola za sebou, dokud nenastane konec.

## Jedno kolo
1. **Příprava bez archivu:** z `STAV.md` („Příště“) vyber 1–3 cíle na každý archiv, podívej se do deníku, `knihy.py ukaz` a do
   `pracovni/`, jestli snímek už nemáš. Číslo snímku si spočítej předem (rejstřík, `folio.py`), ať pět snímků stačí.
2. **Snímky:** před **každým** dalším snímkem `python3 -I tools/kolo.py snimek <archiv> "kniha, snímek"`. Kód 0 = otevři ho
   (rozestup už nástroj počkal), kód 3 = neotvírej a řiď se textem. Počítá se každý otevřený snímek knihy, i orientační.
   Přiblížení a posun téhož snímku se nepočítají, ale dávej mezi ně krok `wait` 5–10 s.
   Výchozí kolo je 5 snímků; FamilySearch strop nemá, jen rozestup 10 s.
3. **Čtení** ze zvětšeného výřezu (`matriky.md` → Čtení písma). Po přechodu ověř, že se obrázek opravdu změnil – podle obsahu,
   ne podle čísla snímku.
4. **Zápis hned:** data, výřez, rámeček, přepis, deník i u neúspěchu, karta knihy, příbuzní a zajímavosti (níže), `kontrola.py`.
5. **`STAV.md`:** jeden odstavec „Kolo N (datum): co je nové. Příště <archiv>: kniha, snímek, koho hledat.“ Starší odstavce kol
   zkracuj – co je hotové a je v deníku, ze `STAV.md` smaž.
6. `python3 -I tools/kolo.py konec <archiv>` → začne pauza (výchozí 10 minut), poslední řádek výpisu říká, co dál.

## Víc archivů najednou
Pauza platí pro archiv, ne pro tebe. Když jde pracovat na více archivech, střídej je: v pauze jednoho dělej kolo na druhém.
- **Každý archiv má vlastní kartu** a zůstává v ní. Nové karty otevři na začátku (skupina Claude), uživatelovy karty neměň.
  Dvě karty téhož archivu nikdy: Digitální badatelna drží knihu v relaci a karty si ji přepisují.
- Čekání na načtení jednoho archivu využij pro krok v druhém (dávky pro různé karty střídej), ale čti a zapisuj vždy jen jeden
  nález naráz, ať se nepopletou.
- Pracuj sám, bez pomocníků v prohlížeči. Vedle prohlížeče můžou jet archivy s nástroji (ARON, Porta fontium…) přes brzdu.
- Nejde-li nic, dělej práci bez archivu: sporná čtení z uložených výřezů, příběhy, zajímavosti, `archivni_dotazy.md`. Teprve pak
  `kolo.py cekej` na pozadí.

## Samostatný režim
**Zapíná ho jen uživatel** výslovným pokynem („pokračuj sám“, „jeď přes noc“). Před prvním během mu jednou řekni a nech si potvrdit:
- na kterých archivech pojedeš a že poběží v jeho Chromu (počítač musí zůstat zapnutý, Chrome otevřený a přihlášený),
- že některé archivy (ZA Opava, AHMP) na úvodní stránce uvádějí, že **aplikace není určena k automatizovanému prohlížení**.
  Samostatný režim je tomu blíž než klikání na pokyn; pomalé tempo riziko zmenšuje, ale svolení archivu to není. Rozhoduje
  uživatel a archiv, u kterého nesouhlasí, vynech,
- kdy skončíš, a že po každém kole uložíš práci do gitu; web se nenasazuje.

Souhlas zapiš do `STAV.md` → „Samostatný režim“ (datum, archivy, konec), ať se neptáš znovu. Pak:
1. `python3 -I tools/kolo.py zacni opava brno digi.example.cz --do 02:00 --limit 75` (bez `--do` do limitu nebo do odvolání;
   `--snimku` a `--pauza` jen na přání uživatele).
2. Dělej kola podle posledního řádku `kolo.py stav`: `PRACUJ` → kolo na volném archivu, `ZAPIŠ` → dopsat a uzavřít,
   `ČEKEJ` → `kolo.py cekej` na pozadí (`run_in_background`), `ČEKÁ NA UŽIVATELE` → napiš mu a dělej práci bez archivu, `KONEC`.
3. Po každém kole `kontrola.py`, `git add` změněných souborů, commit a dvě věty uživateli: co je nové, co bude dál.
   Na nic se neptej, sporné věci nech jako `prob` a do `ISSUES`.
4. **Před každým kolem zkontroluj limity:** týdenní limit Claude (v aplikaci nástroj `get_usage`; když ho nemáš, řekni to
   uživateli předem a domluvte konec časem) a volné místo na disku (`df -h .`). Snímky obrazovky se ukládají do záznamu
   konverzace – 60 kol zabralo přes 3 GB. Pod 5 GB volného místa skonči.
5. **Konec** (čas, limit, disk, došly cíle nebo „dost“): dopiš rozdělané, `kolo.py skonci`, commit a shrnutí: kolik kol, noví
   předci, co se nenašlo, co čeká na uživatele, 2–4 slibné větve.

## Ověření, blokace, výpadky
| Co vidíš | Co udělat |
|---|---|
| ověření „nejsem robot“ (Radware, ALTCHA a jiné) | počkej až 30 s, často projde samo a pokračuješ. Neprojde-li, na nic v něm neklikej: `kolo.py ceka <archiv> "ověření"`, napiš uživateli, ať ho v té kartě vyřeší, a pracuj jinde. Až řekne, že je hotovo: `kolo.py overeno <archiv>` |
| blokace: 403, 429, „zablokováno“, „příliš mnoho požadavků“ | hned přestaň: `slusne.py zastav <web> "důvod"`. Doporučená přestávka je **hodina**, pak zkus jeden snímek. Uživatel to může chtít zkusit dřív: `kolo.py zkus <archiv>`; sám ji nezkracuj. Přijde-li blokace potřetí za den, nech archiv být, dokud nerozhodne uživatel |
| 503 | část dlaždic jednoho snímku a stránka jinak žije = příliš mnoho dlaždic naráz: zmenši přiblížení, počkej 20 s, jednou zkus znovu. Celá stránka nebo opakovaně = blokace |
| 410, starý obrázek u nového čísla | vypršel odkaz (MZA asi po 30 minutách): jednou obnov stránku (F5) |
| „relace vypršela“, dotaz na pokračování | potvrď, knihu otevři znovu trvalým odkazem |
| „Server Exception“ | jednou zavři prohlížení a otevři knihu znovu; opakuje-li se, ber to jako blokaci |

Ověření nikdy neřeš za uživatele ani ho neobcházej; na jinou síť, VPN nebo mobilní data po blokaci nepřecházej.

## Příbuzní a zajímavosti po cestě
Hlavní cíl kola jsou přímí předci. Co po cestě uvidíš, ale zapiš, ať se na to dá navázat:
- **Příbuzný** (sourozenec předka, jeho manžel či manželka a děti, kmotr nebo svědek z rodu) → `SIDE` u nejbližšího předka i s klíčem
  zápisu. Jen podobné jméno → stopa do deníku.
- **Větev, kterou jde rozvinout** (sourozenec s vlastní rodinou, druhé manželství, rod odešel jinam) → jeden řádek do
  `STAV.md` → „Další větve“: kdo, od koho, ves a čp., kniha a snímek, další krok. Sám se do ní nepouštěj, nabídni ji uživateli.
- **Zajímavost** (dvojitá svatba, epidemie, řemeslo, úraz, poznámka faráře, zvláštní jméno) → hned do `data/zajimavosti.md` s odkazem na
  zápis. Po větším počtu kol z nich navrhni příběh i vyprávění „Jak jsme hledali“ (`pribehy.md`).
