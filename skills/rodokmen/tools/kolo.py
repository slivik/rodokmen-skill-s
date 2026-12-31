#!/usr/bin/env python3
"""Kola prohlížení snímků v prohlížeči: pár snímků na archiv, zápis, pauza a znovu (SKILL.md, Šetrně k archivům).

Brzda tools/slusne.py v prohlížeči neplatí. Tohle počítadlo hlídá totéž za ni: kolik snímků kola je už otevřených,
kdy smí další a na kterém archivu se dá zrovna pracovat. Samo nic neotvírá ani nestahuje.
Každý archiv má vlastní kolo i pauzu, takže se v pauze jednoho dá pracovat v druhém.

Použití (z kořene projektu):
  kolo.py snimek <archiv> [popis]     PŘED otevřením každého dalšího snímku. Počká zbytek rozestupu a snímek započítá.
                                      Kód 0 = otevři ho; kód 3 = neotvírej (plné kolo, pauza, blokace, čeká na uživatele)
  kolo.py konec <archiv> [--bez-pauzy]
                                      kolo je přečtené a zapsané v datech → začne pauza (--bez-pauzy jen když uživatel
                                      sám řekne, ať se pokračuje hned)
  kolo.py ceka <archiv> [důvod]       ověření „nejsem robot“ samo neprošlo: archiv stojí, dokud ho nevyřeší uživatel
  kolo.py overeno <archiv>            uživatel ověření vyřešil, dá se pokračovat
  kolo.py zkus <archiv>               uživatel chce po blokaci zkusit archiv dřív než za hodinu (jen v prohlížeči; skripty
                                      stojí dál). Nová blokace archiv zase zastaví
  kolo.py stav                        co je volné, co má pauzu a do kdy; poslední řádek říká, co dělat dál
  kolo.py cekej                       spí, dokud se neuvolní první archiv (spusť na pozadí), pak vypíše stav
Samostatný režim (jen na výslovný pokyn uživatele):
  kolo.py zacni <archiv> [<archiv> …] [--do HH:MM] [--limit 75] [--snimku 5] [--pauza 10]
                                      archivy, konec, při kolika % týdenního limitu skončit, snímků na kolo, minut pauzy
  kolo.py skonci                      konec samostatného režimu

Archiv: opava (digi.archives.cz), brno (mza.cz), familysearch, trebon, praha (eBadatelna), ahmp; jakýkoli jiný archiv adresou webu.
Blokaci (403/429/503, „zablokováno“) zapiš brzdě: slusne.py zastav <web> "důvod" – archiv pak stojí i tady, doporučeně hodinu.
Stav je společný pro celý počítač (jedna IP adresa) ve složce brzdy, soubor kola/kola.json.
"""
import json, os, sys, time

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import slusne  # noqa: E402

SNIMKU, PAUZA = 5, 10                    # snímků na kolo, minut pauzy
ARCHIVY = {                              # název: (web, rozestup snímků v s, počítat snímky do kola?)
    "opava": ("digi.archives.cz", 10, True),
    "brno": ("www.mza.cz", 15, True),
    "familysearch": ("www.familysearch.org", 10, False),
    "trebon": ("digi.ceskearchivy.cz", 10, True),
    "praha": ("ebadatelna.soapraha.cz", 10, True),
    "ahmp": ("digi.ahmp.cz", 10, True),
}
JINE = {"zao": "opava", "mza": "brno", "fs": "familysearch", "ebadatelna": "praha", "třeboň": "trebon"}
KOD = 3
ZRYCHLI = float(os.environ.get("KOLO_ZRYCHLI", "1"))   # jen pro testy: kolikrát kratší čekání


def archiv(nazev):
    """Název nebo adresa → (krátký název, web, rozestup, počítat)."""
    n = nazev.strip().lower()
    n = JINE.get(n, n)
    if n in ARCHIVY:
        return (n, *ARCHIVY[n])
    if "." not in n:
        sys.exit(f"Archiv „{nazev}“ neznám. Umím: {', '.join(ARCHIVY)}, nebo adresu webu.")
    host = (slusne.urlsplit(n if "//" in n else "//" + n).hostname or n)
    skupina = slusne._skupina(host)[0]
    if not skupina:
        sys.exit(f"{host}: tenhle web se nehlídá.")
    for k, (web, roz, poc) in ARCHIVY.items():
        if slusne._skupina(web)[0] == skupina:
            return k, web, roz, poc
    return skupina, host, 10, True


def soubor():
    d = slusne._slozka()
    if not d:
        sys.exit("kolo: do složky brzdy nejde zapisovat, snímky nejde počítat (viz slusne.py stav).")
    d = os.path.join(d, "kola")          # vlastní podsložka: soubory .json v kořeni bere brzda jako weby
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, "kola.json")


class Stav:
    """Načte stav pod zámkem a po skončení bloku ho uloží."""
    def __enter__(self):
        self.path = soubor()
        self.zamek = slusne._Zamek(self.path + ".lock")
        self.zamek.__enter__()
        self.d = slusne._nacti(self.path)
        self.d.setdefault("archivy", {})
        return self.d

    def __exit__(self, typ, *zb):
        try:
            if typ is None:
                slusne._uloz(self.path, self.d)
        finally:
            self.zamek.__exit__(typ, *zb)


def cas(t):
    return time.strftime("%H:%M", time.localtime(t))


def beh(d):
    return d.get("beh") or {}


def nastaveni(d):
    b = beh(d)
    return b.get("snimku", SNIMKU), b.get("pauza", PAUZA)


def konec_behu(d):
    k = beh(d).get("konec")
    return bool(k and time.time() >= k)


def prekazka(d, k, web, pocitat):
    """Proč se na archivu teď nedá otevřít další snímek: (text, čas uvolnění nebo None = čeká na někoho), jinak None."""
    a = d["archivy"].get(k, {})
    ted = time.time()
    if a.get("ceka"):
        return f"čeká na uživatele: {a['ceka']} (od {a.get('ceka_od', '?')})", None
    stop = slusne._nacti(slusne._cesta(slusne._skupina(web)[0])).get("stop", 0)
    if stop > ted and stop > a.get("zkus_pres", 0):
        return f"zastavený brzdou do {cas(stop)} (uživatel může říct dřív: kolo.py zkus {k})", stop
    if a.get("pauza_do", 0) > ted:
        return f"pauza do {cas(a['pauza_do'])}", a["pauza_do"]
    limit = nastaveni(d)[0]
    if pocitat and a.get("snimku", 0) >= limit:
        return f"kolo je plné ({a['snimku']} z {limit}) – dočti a zapiš ho, pak kolo.py konec {k}", 0
    return None


def snimek(nazev, popis):
    k, web, rozestup, pocitat = archiv(nazev)
    with Stav() as d:
        p = "samostatný režim skončil" if konec_behu(d) else (prekazka(d, k, web, pocitat) or [None])[0]
        if p:
            print(f"NEOTVÍRAT: {k} – {p}")
            return KOD
        a = d["archivy"].setdefault(k, {})
        ted = time.time()
        kdy = max(ted, a.get("naposledy", 0) + rozestup / ZRYCHLI)   # rezervace: souběžný proces počká až za ni
        a.update(snimku=a.get("snimku", 0) + 1, naposledy=kdy)
        n, limit = a["snimku"], nastaveni(d)[0]
    if kdy > ted:
        time.sleep(kdy - ted)
    print(f"OTEVŘI: {k}, snímek {n}{f' z {limit}' if pocitat else ''} tohoto kola{f' – {popis}' if popis else ''}")
    return 0


def konec(nazev, bez_pauzy):
    k, _, _, _ = archiv(nazev)
    with Stav() as d:
        a = d["archivy"].setdefault(k, {})
        n, pauza = a.get("snimku", 0), nastaveni(d)[1]
        a.update(snimku=0, kol=a.get("kol", 0) + 1,
                 pauza_do=0 if bez_pauzy else time.time() + pauza * 60 / ZRYCHLI)
        print(f"{k}: kolo uzavřené ({n} snímků), " + ("pokračovat jde hned" if bez_pauzy else f"pauza do {cas(a['pauza_do'])}"))
    return stav()


def sledovane(d):
    """Archivy samostatného režimu, jinak ty, na kterých se pracovalo."""
    return beh(d).get("archivy") or sorted(d["archivy"])


def prehled(d):
    """[(archiv, překážka nebo None, čas uvolnění)]"""
    out = []
    for k in sledovane(d):
        _, web, _, pocitat = archiv(k)
        p = prekazka(d, k, web, pocitat)
        out.append((k, p[0] if p else None, p[1] if p else None))
    return out


def stav():
    with Stav() as d:
        b, radky = beh(d), prehled(d)
        limit, pauza = nastaveni(d)
        if b:
            print("Samostatný režim" + (f" do {cas(b['konec'])}" if b.get("konec") else "")
                  + (f", skončit při {b['limit']} % týdenního limitu" if b.get("limit") else "")
                  + f"; {limit} snímků na kolo, pauza {pauza} min")
        for k, p, _ in radky:
            a = d["archivy"].get(k, {})
            print(f"  {k}: {p or 'volný'} (v kole {a.get('snimku', 0)}, hotových kol {a.get('kol', 0)})")
        volne = [k for k, p, _ in radky if not p]
        plne = [k for k, p, t in radky if p and t == 0]
        casy = [t for _, p, t in radky if p and t]
        if konec_behu(d):
            print("→ KONEC: čas vypršel. Zapiš rozdělané, ulož a spusť kolo.py skonci")
        elif plne:
            print(f"→ ZAPIŠ: {', '.join(plne)}")
        elif volne:
            print(f"→ PRACUJ: {', '.join(volne)}")
        elif casy:
            print(f"→ ČEKEJ do {cas(min(casy))} (kolo.py cekej na pozadí)")
        elif radky:
            print("→ ČEKÁ NA UŽIVATELE: napiš mu, co má v prohlížeči vyřešit")
        else:
            print("→ PRACUJ: žádné kolo neběží")
    return 0


def cekej():
    """Spí do uvolnění prvního archivu nebo do konce samostatného režimu."""
    while True:
        with Stav() as d:
            radky = prehled(d)
            casy = [t for _, p, t in radky if p and t]
            if konec_behu(d) or not casy or any(not p or t == 0 for _, p, t in radky):
                break
            do = min(casy + ([beh(d)["konec"]] if beh(d).get("konec") else []))
        time.sleep(max(0.05, min(30, do - time.time())))   # po kouscích: uživatel mohl mezitím ověření vyřešit
    return stav()


def ceka(nazev, duvod):
    k, _, _, _ = archiv(nazev)
    with Stav() as d:
        d["archivy"].setdefault(k, {}).update(ceka=duvod or "ověření v prohlížeči", ceka_od=cas(time.time()))
    print(f"{k}: stojí, dokud ověření nevyřeší uživatel. Napiš mu to a mezitím pracuj jinde.")
    return 0


def overeno(nazev):
    k, _, _, _ = archiv(nazev)
    with Stav() as d:
        a = d["archivy"].setdefault(k, {})
        a.pop("ceka", None)
        a.pop("ceka_od", None)
    return stav()


def zkus(nazev):
    k, web, _, _ = archiv(nazev)
    with Stav() as d:
        stop = slusne._nacti(slusne._cesta(slusne._skupina(web)[0])).get("stop", 0)
        if stop <= time.time():
            print(f"{k}: žádná blokace zapsaná není.")
        else:
            d["archivy"].setdefault(k, {})["zkus_pres"] = stop   # platí jen pro tuhle stopku, další archiv zase zastaví
            print(f"{k}: otevři jeden snímek. Odmítne-li ho archiv, znovu slusne.py zastav.")
    return stav()


def cislo(volby, jmeno, vychozi, od, do):
    if jmeno not in volby:
        return vychozi
    try:
        n = int(volby[jmeno])
    except ValueError:
        n = None
    if n is None or not od <= n <= do:
        sys.exit(f"{jmeno} má být číslo {od}–{do}.")
    return n


def zacni(args):
    volby, archivy, i = {}, [], 0
    while i < len(args):
        if args[i].startswith("--"):
            if args[i] not in ("--do", "--limit", "--snimku", "--pauza") or i + 1 >= len(args):
                sys.exit(f"Nerozumím „{args[i]}“ – viz kolo.py --help")
            volby[args[i]] = args[i + 1]
            i += 2
        else:
            archivy.append(archiv(args[i])[0])
            i += 1
    if not archivy:
        sys.exit("Napiš, na kterých archivech pracovat, např. kolo.py zacni opava brno --do 02:00")
    b = dict(archivy=list(dict.fromkeys(archivy)), zacatek=time.time(), snimku=cislo(volby, "--snimku", SNIMKU, 1, 10),
             pauza=cislo(volby, "--pauza", PAUZA, 5, 240), limit=cislo(volby, "--limit", 75, 1, 100))
    if "--do" in volby:
        try:
            t = time.strptime(volby["--do"], "%H:%M")
        except ValueError:
            sys.exit("--do má tvar HH:MM, např. --do 02:00")
        n = time.localtime()
        b["konec"] = time.mktime((n.tm_year, n.tm_mon, n.tm_mday, t.tm_hour, t.tm_min, 0, 0, 0, -1))
        if b["konec"] <= time.time():    # čas už dnes byl → zítra
            b["konec"] = time.mktime((n.tm_year, n.tm_mon, n.tm_mday + 1, t.tm_hour, t.tm_min, 0, 0, 0, -1))
    with Stav() as d:
        d["beh"] = b
    return stav()


def skonci():
    with Stav() as d:
        b = d.pop("beh", None)
    print("Samostatný režim skončil." if b else "Žádný samostatný režim neběžel.")
    return 0


def main(a):
    if not a or a[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0
    prikaz, zb = a[0], a[1:]
    if prikaz in ("snimek", "konec", "ceka", "overeno", "zkus") and not zb:
        sys.exit(f"kolo.py {prikaz} <archiv> – viz kolo.py --help")
    if prikaz == "snimek":
        return snimek(zb[0], " ".join(zb[1:]))
    if prikaz == "konec":
        return konec(zb[0], "--bez-pauzy" in zb)
    if prikaz == "ceka":
        return ceka(zb[0], " ".join(zb[1:]))
    if prikaz == "overeno":
        return overeno(zb[0])
    if prikaz == "zkus":
        return zkus(zb[0])
    if prikaz == "zacni":
        return zacni(zb)
    if prikaz in ("stav", "cekej", "skonci") and not zb:
        return {"stav": stav, "cekej": cekej, "skonci": skonci}[prikaz]()
    sys.exit(f"Nerozumím „{' '.join(a)}“ – viz kolo.py --help")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
