"""Test toho, co na web nejde: web/soukromi.json, data/heslo_webu.txt, víc příběhů a pojistka scripts/soukromi.mjs.

Založí ukázkový projekt v dočasné složce, spustí export (bez sestavení webu) a pojistku nad napodobeným dist/.
Potřebuje Node. Z kořene repozitáře:
  python3 -I tests/web/test_soukromi.py skills/rodokmen
"""
import json, os, shutil, subprocess, sys, tempfile

SKILL = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "skills/rodokmen")
vysledky = []
tmp = tempfile.mkdtemp(prefix="soukromi_")
P = os.path.join(tmp, "projekt")


def check(nazev, ok, detail=""):
    vysledky.append(bool(ok))
    print(f"[{'OK ' if ok else 'CHYBA'}] {nazev}{'' if ok else '  ' + str(detail)[:500]}", flush=True)


def cesta(*c):
    return os.path.join(P, *c)


def cti(*c):
    return open(cesta(*c), encoding="utf-8").read()


def zapis(text, *c):
    os.makedirs(os.path.dirname(cesta(*c)), exist_ok=True)
    open(cesta(*c), "w", encoding="utf-8").write(text if isinstance(text, str) else json.dumps(text, ensure_ascii=False))


def export(*a):
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", cesta("tools", "export_web.py"), *a],
                       capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout + r.stderr


def pojistka():
    r = subprocess.run(["node", "scripts/soukromi.mjs"], cwd=cesta("web"), capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout + r.stderr


try:
    subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(SKILL, "tools", "novy_projekt.py"), P, "--ukazka"],
                   check=True, capture_output=True)
    kod, out = export("--nasazeni")
    site = json.loads(cti("web", "src", "data", "site.json"))
    check("bez soukromi.json: deník i dotazy zůstávají", kod == 0 and site["config"]["maDenik"] and site["config"]["maDotazy"]
          and cti("web", "src", "generated", "denik.md").strip(), out)
    check("jeden příběh", os.listdir(cesta("web", "src", "generated", "pribehy")) == ["novakove.md"],
          os.listdir(cesta("web", "src", "generated", "pribehy")))
    check("otázka: obyčejné pole", 'type="password"' not in cti("web", "public", "prihlaseni.html")
          and "{{" not in cti("web", "public", "prihlaseni.html"))

    zaz = json.loads(cti("data", "zaznamy.json"))
    svazek, klic = next((z["svazek"], z["klic"]) for z in zaz if os.path.exists(cesta("vyrezy", z["klic"] + ".jpg")))
    check("obrázek je napřed na webu", os.path.exists(cesta("web", "public", "img", klic + ".jpg")))
    zapis("---\ntitle: Jak jsme hledali\nlead: x\n---\nVeřejné. TAJNÁ VĚTA. [a](/pribehy/novakove/) [b](/pribehy/nikde/)\n",
          "data", "pribehy", "jak-jsme-hledali.md")
    zapis("Modrý Kocour 9\n", "data", "heslo_webu.txt")
    jmeno = next(p["name"] for p in site["people"].values() if p["k"] == 2)
    rok = site["people"][site["root"]]["y"]
    soukromi = {"bez_stranek": ["denik", "dotazy"], "bez_roku_narozeni": [1], "bez_obrazku_svazky": [svazek],
                "nahradit": {"pribehy/jak-jsme-hledali.md": [["TAJNÁ VĚTA", "[vynecháno]"]],
                             "osoby.py": [[jmeno, "Skryté Jméno"]]}, "nesmi_byt_na_webu": ["TAJNÁ"]}
    zapis(soukromi, "web", "soukromi.json")
    kod, out = export("--nasazeni")
    text = cti("web", "src", "data", "site.json")
    site = json.loads(text)
    pr = cti("web", "src", "generated", "pribehy", "jak-jsme-hledali.md")
    check("skrytý deník a dotazy: prázdné", kod == 0 and not site["config"]["maDenik"] and not site["config"]["maDotazy"]
          and not cti("web", "src", "generated", "denik.md").strip() and not cti("web", "src", "generated", "dotazy.md").strip(), out)
    check("rok narození výchozí osoby zmizí i z adresy a faktů", rok and rok[-4:] not in json.dumps(site["people"][site["root"]])
          and rok[-4:] not in site["root"], site["people"][site["root"]])
    check("obrázek svazku zmizí i ze starší kopie", not os.path.exists(cesta("web", "public", "img", klic + ".jpg"))
          and not next(r for r in site["records"] if r["key"] == klic)["img"])
    vejir = cti("web", "src", "generated", "fan.svg")
    check("náhrada v osoby.py platí i ve vějíři", jmeno not in vejir and "Skryté" in vejir, jmeno)
    check("náhrada v textu příběhu", "TAJNÁ" not in pr and "[vynecháno]" in pr, pr)
    check("odkaz na příběh: chybný ohlásí, správný ne", "/pribehy/nikde/" in out and "/pribehy/novakove/" not in out, out)
    login = cti("web", "public", "prihlaseni.html")
    check("heslo ze souboru: pole pro heslo a brána", 'type="password"' in login and "Heslo nesouhlasí" in login
          and "Kocour" not in text + login and "OTEVRENY = false" in cti("web", "cloudflare", "worker.js"))

    zapis("<p>v pořádku</p>", "web", "dist", "index.html")
    kod, out = pojistka()
    check("pojistka: čistý web projde", kod == 0, out)
    for popis, text, c in (("zakázaný text", "něco TAJNÁ něco", ("index.html",)), ("heslo", "x Modrý Kocour 9 x", ("a", "x.js")),
                           ("text rozdělený značkou", "<p>TAJ<b>NÁ</b></p>", ("b.html",)), ("text v entitách", "TAJN&#193;", ("c.html",)),
                           ("text v JSON", '"TAJN\\u00c1"', ("d.json",)),
                           ("skrytý obrázek", "jpg", ("img", klic + ".jpg")), ("skrytý deník", "x", ("denik", "index.html"))):
        shutil.rmtree(cesta("web", "dist"))
        zapis("ok", "web", "dist", "ok.html")
        zapis(text, "web", "dist", *c)
        kod, out = pojistka()
        check(f"pojistka zastaví: {popis}", kod == 1 and c[-1] in out or kod == 1 and "denik" in out, out)

    krest = next(z["klic"] for z in zaz if z.get("druh") == "N")
    drzitel = next(p for p in json.loads(cti("web", "src", "data", "site.json"))["people"].values() if krest in p["records"])
    for popis, zmena in (("rok skrytý, ale zápis o narození zůstal", {"bez_roku_narozeni": [drzitel["k"]]}),
                         ("náhrada v neexistujícím souboru", {"nahradit": {"pribeh/x.md": [["a", "b"]]}}), ("změněný text náhrady", {"nahradit": {"osoby.py": [["tohle tam není", ""]]}}),
                         ("překlep v názvu pole", {"bez_roku": [1]}), ("neznámá stránka", {"bez_stranek": ["mapa"]})):
        zapis(zmena, "web", "soukromi.json")
        kod, out = export("--nasazeni")
        check(f"{popis}: export skončí chybou", kod != 0 and "soukromi.json" in out, out)

    k = drzitel["k"]
    zapis({"bez_roku_narozeni": [k], "zapisy_jinych": {str(k): ["jiny_zapis"]}}, "web", "soukromi.json")
    kod, out = export("--nasazeni")
    check("zápis o narození u skryté osoby: chyba vypíše jeho klíč", kod != 0 and krest in out and "zapisy_jinych" in out, out)
    zapis({"bez_roku_narozeni": [k], "zapisy_jinych": {str(k): [krest]}}, "web", "soukromi.json")
    kod, out = export("--nasazeni")
    check("zápis označený jako cizí (křest dítěte) projde", kod == 0, out)
    zapis({"bez_roku_narozeni": [k], "bez_zapisu": [krest]}, "web", "soukromi.json")
    kod, out = export("--nasazeni")
    check("bez_zapisu: zápis z webu úplně zmizí", kod == 0 and krest not in cti("web", "src", "data", "site.json")
          and not os.path.exists(cesta("web", "public", "img", krest + ".jpg"))
          and not os.path.exists(cesta("web", "public", "zdroje", krest + ".jpg")), out)
    zapis([*zaz, dict(klic="volny_krest", druh="N", datum="1990", svazek=svazek, nazev="x")], "data", "zaznamy.json")
    kod, out = export("--nasazeni")
    check("nedávný zápis o narození bez potvrzení: chyba", kod != 0 and "volny_krest" in out, out)
    osoby = cti("data", "osoby.py")
    zapis(osoby + "\nSIDE.append(dict(k=2, n='Teta', t='sestra', r=['volny_krest']))\n", "data", "osoby.py")
    kod, out = export("--nasazeni")
    check("totéž u příbuzného: chyba", kod != 0 and "volny_krest" in out, out)
    zapis({"bez_roku_narozeni": [k], "bez_zapisu": [krest], "zapisy_jinych": {"*": ["volny_krest"]}}, "web", "soukromi.json")
    kod, out = export("--nasazeni")
    check("potvrzený pro všechny projde", kod == 0, out)
    zapis(osoby + f"\nP[{k}]['r'].append('volny_krest')\n", "data", "osoby.py")
    kod, out = export("--nasazeni")
    check("potvrzení pro všechny nestačí u zápisu, který má skrytá osoba u sebe", kod != 0 and "volny_krest" in out, out)
    zapis(osoby, "data", "osoby.py")
    zapis([dict(img=krest, popis="Tajný popisek", osoby=[k])], "data", "dokumenty.json")
    export("--nasazeni")
    check("bez_zapisu platí i pro dokumenty", "Tajný popisek" not in cti("web", "src", "data", "site.json"))
    zapis([], "data", "dokumenty.json")
    zapis(osoby, "data", "osoby.py")
    zapis(zaz, "data", "zaznamy.json")
    zapis("krátké!\n", "data", "heslo_webu.txt")
    check("krátké heslo: chyba", export("--nasazeni")[0] != 0)
    zapis("Modrý Kocour 9\n", "data", "heslo_webu.txt")
    zapis({"bez_roku_narozeni": [k], "zapisy_jinych": [krest]}, "web", "soukromi.json")
    check("zapisy_jinych bez čísla osoby: chyba", export("--nasazeni")[0] != 0)
    puvodni = cti("data", "osoby.py")
    zapis(puvodni + f"\nP[{k // 2}].setdefault('r', []).append({krest!r})\n", "data", "osoby.py")
    zapis({"bez_roku_narozeni": [k, k // 2], "zapisy_jinych": {str(k): [krest]}}, "web", "soukromi.json")
    kod, out = export("--nasazeni")
    check("skrytý rodič i dítě: výjimka rodiče neplatí pro dítě", kod != 0 and f"osoba {k // 2} " in out, out)
    zapis(puvodni, "data", "osoby.py")
    zapis({"bez_roku_narozeni": [k // 2 if k > 1 else k * 2]}, "web", "soukromi.json")
    zapis(cti("data", "osoby.py") + f"\nSAME[{k}] = {k // 2 if k > 1 else k * 2}\n", "data", "osoby.py")
    kod, out = export("--nasazeni")
    check("zápis u téže osoby pod jiným číslem: chyba", kod != 0 and krest in out, out)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print(f"\n{sum(vysledky)} z {len(vysledky)} správně")
sys.exit(0 if all(vysledky) else 1)
