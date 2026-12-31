# Rodokmen – skill pro Claude Code

![Rodokmen z matrik a rodinný web – vějíř předků, mapa a zajímavosti](docs/banner.jpg)

Claude vás provede tvorbou rodokmenu **od rodinných vzpomínek přes digitalizované matriky až k hezkému rodinnému webu**
s vějířem předků, mapou, příběhem rodu a výřezy původních zápisů s přepisem a překladem.
Je určený pro lidi, kteří genealogii nikdy nedělali a neprogramují – technickou práci dělá Claude, vy dodáváte
znalost rodiny a rozhodujete.

Vznikl při skutečném hledání předků jedné rodiny.

**Tohle je samostatná verze skillu.** Vychází z [rodokmen-skill](https://github.com/sarsonj/rodokmen-skill) 0.13.1 od
Jindřicha Šaršona, který ho vymyslel a napsal, a dál se vyvíjí zvlášť. Čím se liší: čte matriky v kolech ve vašem Chromu a umí
pokračovat sám bez dozoru, střídá archivy, web má víc příběhů, heslo, vlastní doménu a nastavení, co na něj nepatří.

**Správce této verze:** [slivik](https://github.com/slivik)

**Aktuální verze: 1.0.0 (vydána 31. 12. 2026).** Jak aktualizovat, najdete v části [Aktualizace](#aktualizace), přehled změn
po verzích v [CHANGELOG.md](CHANGELOG.md).

**I v Codexu (zkušebně).** Skill vzniká pro Claude Code, nainstalujete ho ale i do Codexu, viz
[Instalace](#instalace). Práce v kolech v prohlížeči je vyzkoušená jen v Claude Code. Kde se dál píše o Claudovi, platí to i pro Codex, pokud není uvedeno jinak.

> **Než začnete**
>
> Tento skill **nenahrazuje genealoga** ani zkušeného badatele. Je to pomůcka, která umí rychle projít hodně matrik.
> Umělá inteligence ale dělá chyby: špatně přečte jméno, splete si dva Jany ze stejné vsi nebo spojí rodiny, které
> k sobě nepatří. Skill se tomu snaží bránit – u každého údaje je zdroj a výřez původního zápisu, údaje se navzájem
> kontrolují a nejisté věci jsou označené. Za správnost rodokmenu ale ručíte vy. Používáte ho na vlastní odpovědnost.
>
> Původní projekt vznikl i jako **test toho, kam současná AI dosáhne**. Autor chtěl zkusit úkol, který je opravdu těžký:
> kurrent, latina, zkratky farářů, stejná jména a dlouhé řetězce závěrů. Výsledky ho překvapily, ale nejsou to
> výsledky profesionála.
>
> Kdo potřebuje rodokmen, na který se dá spolehnout (dědictví, publikace, sporné případy), nebo se zasekne na místě,
> kam matriky nestačí, ať se obrátí na genealoga. Začít můžete u
> [České genealogické a heraldické společnosti](https://www.genealogie.cz) (Praha a pobočky po Čechách) nebo
> u [Moravské genealogické a heraldické společnosti](https://www.mghs.cz) (Brno). Obě pořádají kurzy a přednášky
> a mají knihovnu. Rodokmen ze skillu, kde je u každého údaje zdroj a snímek, může genealogovi posloužit jako dobrý
> podklad.
>
> **Jste genealog nebo zkušený badatel?** Budu rád za kritiku. Když uvidíte chybu v postupu, ve čtení nebo v tom,
> co skill radí, [založte issue](https://github.com/slivik/rodokmen-skill-s/issues). Vaše zkušenost
> je přesně to, co AI chybí.

**Přečetla AI něco špatně, něco nefunguje nebo jste narazili na jiný problém?**
[Založte prosím issue na GitHubu →](https://github.com/slivik/rodokmen-skill-s/issues/new)
(víc v části [Zpětná vazba](#zpětná-vazba-a-vaše-zkušenosti)).

## Jak vypadá web
Ukázkový web s vymyšlenou rodinou Novákových (260 předků v 11 generacích) má na úvodní stránce příběh rodu, zajímavosti,
mapu, kde předci žili, osm rodů a vějíř předků. Další stránky: rodokmen po rodinách, karty osob, výřezy zápisů
s přepisem a překladem, „Co hledáme“ a deník hledání. **[Podívejte se na celou úvodní stránku ukázky →](docs/ukazka-web.png)**

## Co budete potřebovat
- **Claude Code** (aplikace pro Mac/Windows nebo příkazová řádka) a placené předplatné Claude. Rodokmen je
  dlouhá práce – počítejte s několika večery a s tím, že spotřebuje dost kreditů. Nejlevnější tarif **Pro bude
  nejspíš málo** (stačí na vyzkoušení), na celý rodokmen počítejte aspoň s nejnižším tarifem **Max**.
  Po dokončení můžete předplatné zase snížit nebo zrušit, web i data vám zůstanou.
  Zkušebně jde místo něj použít i **Codex** s vlastním předplatným.
- **Počítač s macOS nebo Windows** (obojí vyzkoušeno; Windows 11 s Pythonem z python.org a Git Bashem).
  Linux by měl fungovat, ale vyzkoušený není.
- Programy **Python 3, Node.js, ImageMagick a git**. Nemusíte je instalovat předem – Claude zkontroluje, co chybí,
  a pomůže s instalací (na Macu přes [Homebrew](https://brew.sh), na Windows přes winget).
- Pro Prahu, střední a jižní Čechy, Moravu a Slezsko (SOA Praha, AHMP, SOA Třeboň, MZA Brno, ZA Opava) a FamilySearch
  rozšíření **Claude in Chrome**. Tyto archivy stahovací nástroje nepouštějí, Claude proto čte matriky ve vašem Chromu,
  pomalu a po pár snímcích. Když archiv chce ověřit, že nejste robot, vyřešíte to vy. Bez rozšíření můžete posílat snímky
  obrazovky sami.
- Volitelně účet na [Cloudflare](https://www.cloudflare.com) (zdarma, založíte ho při zveřejnění), pokud chcete web zveřejnit pro rodinu.

## S jakými modely to vzniklo
AI se vyvíjí rychle a za pár měsíců může skill dávat lepší, nebo jen jiné výsledky. Proto je tu uvedeno, s čím byl
vyzkoušený.

- **Stav k 31. 12. 2026 (verze 1.0.0):** v Claude Code používejte jako hlavní model **Claude Opus 5.6**, staré písmo
  čte výrazně lépe než předchozí Opus 5.5. Pomocníci, kteří hledají a čtou matriky jako první, běží na
  **Claude Sonnet 5.6**. Každý jejich nález pak hlavní model ověřuje na snímku.
- **V Codexu** (zkušebně) doporučuji na čtení matrik model **GPT-6.3-Astra**.
- Skill vznikal s modely Opus 5.5 a Sonnet 5.5 a je vyzkoušený na několika skutečných rodokmenech (největší má
  243 předků v 11 generacích a 192 matričních zápisů). Výsledek se porovnával s větví, kterou jsme léta dělali ručně.

S jiným nebo slabším modelem počítejte s víc chybami ve čtení starého písma.

## Instalace
V Claude Code nebo v Codexu napište:
```
Nainstaluj mi plugin rodokmen z https://github.com/slivik/rodokmen-skill-s
```
AI se postará o zbytek a poradí, kdyby něco chybělo. Pak aplikaci restartujte.

Skill vzniká a zkouší se hlavně v Claude Code, podpora Codexu je zkušební. Codex standardně blokuje internet, proto se vás
zeptá, jestli ho pro složku rodokmenu povolit. Hlídač sítě v něm nefunguje.

Radši to uděláte sami? V terminálu stačí (potřebujete git):
```
claude plugin install rodokmen --marketplace slivik/rodokmen-skill-s
```
V Codexu `codex plugin marketplace add slivik/rodokmen-skill-s` a pak `codex plugin add rodokmen@rodokmen-skill`.

### Aktualizace
Napište **„Aktualizuj plugin rodokmen“** a pak aplikaci restartujte. Rozpracovaný projekt vám AI při další
práci sám nabídne aktualizovat na novou verzi (vaše data i vlastní úpravy webu a nástrojů zůstanou, změny šablony se
do nich sloučí).

Aby se nové verze v Claude Code stahovaly samy, zapněte jednou v `/plugin` na kartě **Marketplaces** u `rodokmen-skill`
**Enable auto-update**.

## První spuštění
1. Spusťte Claude Code (klidně v domovské složce) a napište třeba:
   > Chci udělat rodokmen své rodiny.

   nebo přímo `/rodokmen`.
2. Claude zkontroluje programy, založí složku projektu (např. `~/Rodokmen`) a začne se ptát na rodinu.
   Připravte si, co víte o rodičích, prarodičích a pradědečcích, a rodinné dokumenty (rodné a oddací listy, parte,
   fotky, kroniky) – stačí vyfotit mobilem.
3. **Příště otevírejte Claude Code přímo ve složce projektu** (`cd ~/Rodokmen && claude`, nebo v aplikaci
   vyberte tuto složku). Claude si přečte, kde jste skončili, a naváže.

Chcete nejdřív vidět, jak web vypadá? Řekněte: *„Ukaž mi ukázkový web.“* Claude založí ukázkový projekt
s vymyšlenou rodinou a spustí náhled.

## Jak to probíhá
| Fáze | Co děláte vy | Co dělá Claude |
|---|---|---|
| 0. Příprava | potvrdíte instalaci programů | založí projekt |
| 1. Rozhovor | vyprávíte, dodáte dokumenty, zeptáte se příbuzných | zapisuje, čte dokumenty, navrhuje otázky |
| 2. Matriky | rozhodujete sporná místa | hledá svazky, stahuje a čte zápisy, dělá výřezy, přepisy a překlady, vede deník hledání |
| 3. Příběhy | doplníte rodinné historky, schválíte texty | průběžně sbírá zajímavosti, napíše „Příběh <vašeho rodu>“ |
| 4. Web | díváte se a říkáte, co upravit | staví web a ukazuje náhled |
| 5. Zveřejnění | založíte účet na Cloudflare (nebo Netlify), schválíte obsah | nasadí web s přihlášením rodinnou otázkou |

Matriky jsou online jen do určitého data: narození starší než 100 let, sňatky a úmrtí starší než 75 let.
O mladší údaje se žádá na matričním úřadě. Claude vám řekne, kdy to je potřeba.

## Co je v repozitáři
```
skills/rodokmen/
  SKILL.md           průvodce pro Clauda (fáze, pravidla)
  reference/         podrobné návody: příprava počítače, čtení matrik, portály archivů, metodika
                     (spojování záznamů, mrtvé body, prameny mimo ČR), formát dat, web, soukromí
  tools/             nástroje v Pythonu (ARON, výřezy, rámečky, mapa, kontrola dat, export do webu, vějíř)
  template/          šablona projektu: prázdná data, ukázková rodina, web (Astro)
.claude-plugin/      instalace jako plugin
```

## Co umí a co ne
- **Hotové nástroje** (bez prohlížeče) mají: východní Čechy (SOA Zámrsk, ARON), západní Čechy (SOA Plzeň,
  Porta fontium) a z Prahy policejní přihlášky 1850–1914. Pražské matriky (AHMP) jdou jen přes prohlížeč.
  Pro severní Čechy (SOA Litoměřice) stahuje snímky nástrojem, knihu ale najde přes prohlížeč. Pro Rakousko je
  postup přes Matriculu.
- **Jen přes prohlížeč:** střední Čechy (SOA Praha, eBadatelna – i urbáře a gruntovní knihy), jižní Čechy
  (SOA Třeboň) a Morava (MZA Brno) – tyto archivy od listopadu 2026 stahovací nástroje odmítají, Claude proto
  zápis přiblíží v prohlížeči a uloží snímek obrazovky. Opava taky přes prohlížeč. Funguje to, ale je to
  pomalejší.
- **Samostatný režim:** na váš pokyn Claude pokračuje sám, třeba přes noc: pět snímků, zápis, deset minut pauza a mezitím jiný
  archiv. Skončí v zadaný čas nebo při zadaném podílu týdenního limitu. Některé archivy píšou, že jejich aplikace není určená
  k automatizovanému prohlížení – jestli tam režim použít, rozhodujete vy.
- U úředníků, vojáků a lékařů hledá i v **dobových novinách** (ANNO, Kramerius) – kariéra, vyznamenání, parte.
- Umí načíst **rodinný strom z MyHeritage** a dalších služeb (export GEDCOM, z MyHeritage i zálohu stromu z programu
  Family Tree Builder) a udělat z něj plán hledání.
- Průběžně sbírá **zajímavosti** (svatby na poslední chvíli, rod sto let v jednom domě…) a s vámi napíše
  **Příběh vašeho rodu** – hlavní článek webu.
- Claude čte staré písmo dobře, ale ne bezchybně. Proto ke každému zápisu ukládá výřez s vyznačeným místem,
  aby se to dalo zkontrolovat, a nejistá místa označuje otazníkem.
- Placené služby (MyHeritage, Ancestry) Claude hromadně neprochází – vede to k zablokování účtu.

## Nastavení
Nic nastavovat nemusíte. Když chcete něco změnit, třeba velikost mezipaměti snímků, řekněte to Claudovi; přehled je
v [docs/nastaveni.md](docs/nastaveni.md).

## Soukromí
Projekt obsahuje osobní údaje vaší rodiny. Zůstává na vašem počítači. Web je chráněný rodinnou otázkou nebo heslem
a není indexovaný vyhledávači; bez nich ho nástroj nenasadí. Co na web nepatří (deník, roky narození,
cizí obrázky), nastavíte a před každým nahráním se to zkontroluje. Je to lehká ochrana proti náhodným
návštěvníkům, ne trezor: kdo zná odpověď, vidí všechno, co na web dáte. Claude má pokyn psát o žijících lidech
jen jméno a rok narození a před zveřejněním s vámi projít, co o nich web říká – kód to ale nevynucuje,
rozhodnutí je na vás.
Pokud projekt chcete zálohovat na GitHub, použijte **soukromý** repozitář.

## Zpětná vazba a vaše zkušenosti
**Chyby a problémy** – AI špatně přečetla zápis, spojila nesprávné lidi, nějaký krok nefunguje nebo spadl nástroj –
prosím [založte jako issue na GitHubu](https://github.com/slivik/rodokmen-skill-s/issues/new) (stačí bezplatný účet).
Popište, co se stalo, a pokud jde o čtení zápisu, přidejte odkaz na snímek v archivu. Issues jsou veřejné, proto
do nich nepište údaje o žijících lidech.

Claude si během práce zapisuje do `poznamky_pro_skill.md` (v projektu), co by šlo zlepšit: chyby, nové archivy, postupy
a nápady, bez údajů o vaší rodině. Nic se neposílá samo – když budete chtít, vložte je jako issue.

## Bezpečnost
Skill je obyčejný text (návod pro Clauda) a pár skriptů v Pythonu. Všechno si můžete před instalací prohlédnout
tady v repozitáři.
- **Žádný automaticky spouštěný kód.** Plugin nemá hooky ani MCP servery. Skripty spouští jen Claude, když je
  při práci potřebuje, a Claude Code se vás na ně zeptá.
  Jediná výjimka je volitelný **hlídač sítě**. Claude se na něj zeptá při zakládání projektu a bez vašeho souhlasu
  se nezapne. Je to malý skript v projektu (`tools/hlidac_site.py`, hook v `.claude/settings.json` projektu). Před
  každým příkazem i čtením stránky přes WebFetch zkontroluje, jestli nejde na web archivu mimo brzdu, a takový příkaz
  zamítne. Sám nic nestahuje
  ani nikam neposílá. Vypnete ho příkazem `novy_projekt.py <projekt> --bez-hlidace`.
- **Brzda proti zablokování archivem.** Archivy blokují IP adresu po sérii rychlých dotazů. Nástroje proto mají
  společný limit pro každý web (`tools/slusne.py`) a po varování archivu se zastaví. V prohlížeči doporučuje hodinu, zkrátit ji můžete vy. Projekt má
  v `.claude/settings.json` zakázané přímé `curl` a `wget`, stahuje se jen přes brzdu.
- **Kam skripty sahají:** zapisují do složky projektu rodokmenu (stažené snímky, mezivýsledky, web).
  Výjimkou jsou dočasné soubory systému, stav brzdy (pár malých souborů v `~/.cache/rodokmen_slusne`, na Windows
  v `%LOCALAPPDATA%`), mezipaměť stažených snímků (`~/.cache/rodokmen_snimky`, nejvýš 5 GB, lze kdykoli smazat),
  složka `~/.rodokmen_sdilene` (co Claude zjistil o farách a knihách a vaše souhlasy s podmínkami portálů; tu nemažte),
  npm při instalaci webu a přihlášení nástroje pro nasazení (Cloudflare, Netlify, CapRover), pokud web zveřejňujete. Mimo
  projekt nic nemažou ani nepřepisují – kromě nejdéle nepoužitých snímků ve vlastní mezipaměti nad limitem.
- **Na které servery chodí:** archivní portály (ARON SOA Zámrsk, SOA Třeboň, SOA Plzeň – Porta fontium, SOA Praha –
  eBadatelna, AHMP, Národní archiv, SOA Litoměřice, Matricula, zayt.org), hřbitovy a oběti perzekuce
  (cintoriny.sk, Raum der Namen v Mauthausenu, a po vašem souhlasu s podmínkami portálu holocaust.cz a Arolsen Archives),
  Encyklopedie dějin města Brna, noviny (ANNO, Kramerius), OpenStreetMap (mapa a souřadnice obcí) a při instalaci webu registr npm.
  Na Cloudflare (nebo Netlify) jen tehdy, když web sami zveřejníte. Nikam jinam nic neposílají, ani vaše data, ani poznámky.
- **Doporučení:** nechte v Claude Code zapnuté schvalování příkazů, aspoň dokud si nezvyknete, co Claude dělá.
  Obecně instalujte skilly a pluginy jen od lidí, kterým věříte. Skill nikdo předem nekontroluje a Claude se
  jeho návodem řídí.

## Licence
Skill je pod licencí [MIT](LICENSE): smíte ho volně používat, upravovat a šířit dál, jen zachovejte uvedení autora (Jindřich Šaršon)
a této verze (slivik).
