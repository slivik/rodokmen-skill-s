"""Test počítadla kol (tools/kolo.py): limit snímků, pauza, souběžné archivy, blokace, ověření, samostatný režim.

Stav je v dočasné složce (SLUSNE_STAV), čekání zkracuje KOLO_ZRYCHLI. Do sítě nechodí. Z kořene repozitáře:
  python3 -I tests/kolo/test_kolo.py skills/rodokmen
"""
import json, os, shutil, subprocess, sys, tempfile, time

TOOLS = os.path.join(os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "skills/rodokmen"), "tools")
vysledky = []
tmp = tempfile.mkdtemp(prefix="kolo_")


def check(nazev, ok, detail=""):
    vysledky.append(bool(ok))
    print(f"[{'OK ' if ok else 'CHYBA'}] {nazev}{'' if ok else '  ' + str(detail)[:600]}", flush=True)


def n(nastroj, *a, zrychli="1000"):
    env = dict(os.environ, SLUSNE_STAV=os.path.join(tmp, "stav"), KOLO_ZRYCHLI=zrychli)
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(TOOLS, nastroj), *a], capture_output=True,
                       text=True, encoding="utf-8", env=env, timeout=60)
    return r.returncode, r.stdout + r.stderr


def kolo(*a, **k):
    return n("kolo.py", *a, **k)


try:
    kody = [kolo("snimek", "opava")[0] for _ in range(6)]
    check("pět snímků projde, šestý ne", kody == [0] * 5 + [3], kody)
    kod, out = kolo("stav")
    check("plné kolo: poslední řádek říká zapsat", "→ ZAPIŠ: opava" in out, out)
    check("druhý archiv je mezitím volný", kolo("snimek", "brno")[0] == 0)
    kod, out = kolo("konec", "opava", zrychli="1")
    check("konec kola spustí pauzu a nabídne druhý archiv", "pauza do" in out and "→ PRACUJ: brno" in out, out)
    kod, out = kolo("snimek", "https://digi.archives.cz/da/x")
    check("v pauze snímek ne (archiv poznaný podle adresy)", kod == 3 and "opava – pauza do" in out, out)
    n("slusne.py", "zastav", "archiv.example.org", "HTTP 403")
    check("jiný archiv podle adresy: blokace platí", kolo("snimek", "archiv.example.org")[0] == 3)
    kolo("zkus", "archiv.example.org")
    check("uživatel to zkusí dřív: snímek projde, skripty stojí dál", kolo("snimek", "archiv.example.org")[0] == 0
          and "archiv.example.org" in n("slusne.py", "stav")[1])
    time.sleep(1.1)
    n("slusne.py", "zastav", "archiv.example.org", "HTTP 403")
    check("nová blokace archiv zase zastaví", kolo("snimek", "archiv.example.org")[0] == 3)
    kolo("konec", "opava", "--bez-pauzy")
    check("--bez-pauzy: nové kolo hned", kolo("snimek", "opava")[0] == 0)
    kolo("konec", "brno")            # pauza 0,6 s
    time.sleep(0.8)
    check("po pauze nové kolo", kolo("snimek", "brno")[0] == 0)
    check("FamilySearch nemá strop na kolo", all(kolo("snimek", "fs")[0] == 0 for _ in range(7)))

    t = time.time()
    kolo("snimek", "opava", zrychli="10")
    kolo("snimek", "opava", zrychli="10")
    check("rozestup snímků se dočká (10 s / 10)", time.time() - t >= 0.95, time.time() - t)

    kolo("ceka", "brno", "ALTCHA")
    kod, out = kolo("snimek", "brno")
    check("čeká na uživatele: snímek ne", kod == 3 and "ALTCHA" in out, out)
    kolo("overeno", "brno")
    check("po vyřešení ověření se pokračuje", kolo("snimek", "brno")[0] == 0)

    n("slusne.py", "zastav", "www.mza.cz", "HTTP 403")
    st = json.load(open(os.path.join(tmp, "stav", "mza.cz.json"), encoding="utf-8"))
    check("ruční stopka trvá hodinu", 3500 < st["stop"] - time.time() <= 3600, st)
    kod, out = kolo("snimek", "brno")
    check("blokace z brzdy platí i pro kolo", kod == 3 and "zastavený brzdou" in out, out)
    n("slusne.py", "odblokuj", "mza.cz")
    n("slusne.py", "zastav", "www.mza.cz", "HTTP 403")
    n("slusne.py", "zastav", "www.mza.cz", "HTTP 403")
    st = json.load(open(os.path.join(tmp, "stav", "mza.cz.json"), encoding="utf-8"))
    check("opakovaná ruční stopka se neprodlužuje", st["stop"] - time.time() <= 3600, st)
    check("opava dál jede", "PRACUJ: familysearch, opava" in kolo("stav")[1], kolo("stav")[1])
    kod, out = n("slusne.py", "stav")
    check("slusne.py stav počítadlo nebere jako web", kod == 0 and "kola" not in out.replace(tmp, ""), out)

    kod, out = kolo("zacni", "opava", "brno", "--do", "02:00", "--limit", "60", "--snimku", "3")
    check("zacni: nastavení ve stavu", kod == 0 and "do 02:00" in out and "60 %" in out and "3 snímků" in out, out)
    check("zacni: jen vyjmenované archivy", "familysearch" not in out, out)
    kod, out = kolo("zacni", "opava", "--snimku", "50")
    check("nesmyslný počet snímků odmítne", kod not in (0, 3) and "1–10" in out, out)
    p = os.path.join(tmp, "stav", "kola", "kola.json")
    d = json.load(open(p, encoding="utf-8"))
    d["beh"]["konec"] = time.time() - 1
    json.dump(d, open(p, "w", encoding="utf-8"))
    kod, out = kolo("snimek", "opava")
    check("po čase konce snímek ne", kod == 3 and "skončil" in out, out)
    check("stav hlásí konec", "→ KONEC" in kolo("stav")[1])
    kolo("skonci")
    check("po skonci se dá pracovat dál", kolo("snimek", "opava")[0] in (0, 3) and "→ KONEC" not in kolo("stav")[1])

    shutil.rmtree(os.path.join(tmp, "stav"))
    kolo("snimek", "opava")
    kolo("konec", "opava")
    t = time.time()
    kod, out = kolo("cekej")
    check("cekej se probudí po pauze", kod == 0 and "→ PRACUJ: opava" in out and time.time() - t < 10, out)
    kod, out = kolo("snimek", "kdovico")
    check("neznámý archiv = srozumitelná chyba", kod == 1 and "neznám" in out, out)
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print(f"\n{sum(vysledky)} z {len(vysledky)} správně")
sys.exit(0 if all(vysledky) else 1)
