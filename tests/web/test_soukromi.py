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

    # zápis o narození citovaný i u dítěte: vlastní rok zastaví, jiný rok (křest dítěte) projde
    k, puvodni = drzitel["k"], cti("data", "osoby.py")
    zapis({"bez_roku_narozeni": [k]}, "web", "soukromi.json")
    zapis(puvodni + f"\nP[{k // 2}].setdefault('r', []).append({krest!r})\n", "data", "osoby.py")
    kod, out = export("--nasazeni")
    check("vlastní zápis o narození citovaný i u dítěte: export skončí chybou", kod != 0 and "bez_roku_narozeni" in out, out)
    zapis(cti("data", "osoby.py") + f"\nP[{k}].update(y='1850–1920', f=['* 1850 Holice'])\n", "data", "osoby.py")
    kod, out = export("--nasazeni")
    check("křest dítěte u rodiče nevadí", kod == 0, out)
    zaklad = cti("data", "osoby.py")
    for rok_osoby in ("? – 1980", "asi 1850", "1850?", "† 1920", "po 1850", "", "1850 nebo 1851", "* 1850–1855", "1850 (asi)", "1889–1950"):
        zapis(zaklad + f"\nP[{k}].update(y={rok_osoby!r}, f=[])\n", "data", "osoby.py")
        kod, out = export("--nasazeni")
        check(f"nejistý rok osoby „{rok_osoby}“: export skončí chybou", kod != 0 and "bez_roku_narozeni" in out, out)
    for fakt, projde in (("* 1850 nebo 1890 Holice", False), ("* 3. 5. 1850 Holice čp. 112", True), ("* 5/1850, Holice", True)):
        zapis(zaklad + f"\nP[{k}].update(y='1850–1920', f=[{fakt!r}])\n", "data", "osoby.py")
        kod, out = export("--nasazeni")
        check(f"fakt „{fakt}“: export {'projde' if projde else 'skončí chybou'}", (kod == 0) == projde, out)
    zapis(zaklad.replace(krest, "krest_bez_data"), "data", "osoby.py")
    zapis([dict(z, klic="krest_bez_data", datum="") if z["klic"] == krest else z for z in zaz], "data", "zaznamy.json")
    kod, out = export("--nasazeni")
    check("zápis bez data: export skončí chybou", kod != 0 and "bez_roku_narozeni" in out, out)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print(f"\n{sum(vysledky)} z {len(vysledky)} správně")
sys.exit(0 if all(vysledky) else 1)
