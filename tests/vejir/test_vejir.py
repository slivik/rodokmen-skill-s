"""Test plakátu vějíře (tools/fan_chart.py): PDF, --meritko a roky skryté na webu (web/soukromi.json).

Potřebuje Google Chrome nebo Chromium (bez něj zkouší jen SVG). Z kořene repozitáře:
  python3 -I tests/vejir/test_vejir.py skills/rodokmen
"""
import json, os, re, shutil, struct, subprocess, sys, tempfile

SKILL = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "skills/rodokmen")
vysledky = []


def check(nazev, ok, detail=""):
    vysledky.append(bool(ok))
    print(f"[{'OK ' if ok else 'CHYBA'}] {nazev}{'' if ok else '  ' + str(detail)[:500]}", flush=True)


tmp = tempfile.mkdtemp(prefix="vejir_")
try:
    p = os.path.join(tmp, "projekt")
    subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(SKILL, "tools", "novy_projekt.py"), p, "--ukazka"],
                   check=True, capture_output=True)

    def vejir(*a):
        r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(p, "tools", "fan_chart.py"), *a],
                           capture_output=True, text=True, encoding="utf-8")
        return r.returncode, r.stdout + r.stderr

    out = os.path.join(p, "vystupy")
    kod, text = vejir(out, "--meritko", "2")
    check("SVG vzniklo", kod == 0 and os.path.isfile(os.path.join(out, "rodokmen_vejir.svg")), text)
    if "chybí Google Chrome" in text:
        print("přeskočeno: PDF a PNG (chybí Chrome)")
    else:
        pdf = open(os.path.join(out, "rodokmen_vejir.pdf"), "rb").read()
        check("PDF má jednu stránku v rozměru plakátu", pdf[:5] == b"%PDF-" and len(re.findall(rb"/Type\s*/Page\b", pdf)) == 1
              and re.search(rb"/MediaBox\s*\[0 0 3450(\.\d+)? 42(37|38)(\.\d+)?\]", pdf), re.findall(rb"/MediaBox[^\]]*\]", pdf))
        png = open(os.path.join(out, "rodokmen_vejir.png"), "rb").read(32)
        check("--meritko 2: PNG dvakrát větší", struct.unpack(">II", png[16:24]) == (9200, 11300), struct.unpack(">II", png[16:24]))
    kod, text = vejir(out, "--meritko", "9")
    check("nesmyslné měřítko odmítne", kod != 0 and "1–2.8" in text, text)

    hrefs, svg = os.path.join(tmp, "h.json"), os.path.join(tmp, "web.svg")
    json.dump({}, open(hrefs, "w"))
    vejir(svg, "--web", hrefs)
    pred = open(svg, encoding="utf-8").read()
    ns = {}
    exec(open(os.path.join(p, "data", "osoby.py"), encoding="utf-8").read(), ns)
    rok = re.search(r"\d{4}", ns["P"][2]["y"])[0]
    json.dump({"bez_roku_narozeni": [2]}, open(os.path.join(p, "web", "soukromi.json"), "w"))
    vejir(svg, "--web", hrefs)
    po = open(svg, encoding="utf-8").read()
    check("bez_roku_narozeni: rok z webového vějíře zmizí", rok in pred and po.count(rok) < pred.count(rok), rok)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print(f"\n{sum(vysledky)} z {len(vysledky)} správně")
sys.exit(0 if all(vysledky) else 1)
