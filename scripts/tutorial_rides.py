"""Tablet entry points and answers for ScratchJr tutorials."""
from html import escape
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import hashlib
import json

PUBLIC = "https://scoalaaltfelexploratori.github.io/Pregatitoare1/scratchjr/Tutorials/"
BUS = "01-drive-across-the-city"


def classroom_view(html, *styles):
    """Keep local exercise links but hide course navigation when opened with ?clasa=1."""
    links = ''.join(f'<link rel="stylesheet" href="{style}">' for style in (*styles, "../rides.css"))
    return html.replace("</head>", links + '''
<style>html.clasa :is(.bar, .turn) { display: none; }</style>
<script>if (new URLSearchParams(location.search).has("clasa")) document.documentElement.classList.add("clasa");</script></head>''')


def save_import(folder, key, title, model):
    model["name"] = title
    data = (folder / "import" / (key + ".png")).read_bytes()
    name = hashlib.md5(data).hexdigest()+".png"
    model["thumbnail"]["md5"] = name
    with ZipFile(folder / "import" / (key + ".sjr"), "w") as archive:
        for path, content in [("project/data.json", json.dumps(model, ensure_ascii=False).encode()),
                              ("project/thumbnails/"+name, data)]:
            archive.writestr(ZipInfo(path, (2026,12,17,0,0,0)), content, compress_type=ZIP_DEFLATED)


def prepare_race(folder):
    with ZipFile(folder / "solutie.sjr") as archive:
        model = json.loads(archive.read("project/data.json"))
    scene = model["json"]["page1"]
    for actor in scene["sprites"]:
        scene[actor]["scripts"] = []
    save_import(folder, "Cursa", "Cursa-start", model)


def prepare_taxi(folder):
    def readfile(name):
        with ZipFile(folder / (name + ".sjr")) as archive:
            return json.loads(archive.read("project/data.json"))

    for key, base, title in [("Taxi", "solutie", "Taxi-start"), ("Luca", "retur", "Mara si Luca")]:
        model = readfile(base)
        scene = model["json"]["page1"]
        if key == "Taxi":
            for actor in scene["sprites"]:
                scene[actor]["scripts"] = []
        else:
            scene["p1_luca"] = readfile("puzzle")["json"]["page1"]["p1_luca"]
            scene["p1_luca"]["scripts"] = []
            for order in ["sprites", "layers"]:
                scene[order].append("p1_luca")
        save_import(folder, key, title, model)


def qr(folder, project, label):
    path = "import/qr-" + Path(project).stem.lower() + ".png"
    # The images are checked in. Rebuild only missing codes (requires qrcode).
    if not (folder / path).exists():
        import qrcode
        code = qrcode.QRCode(box_size=8, border=4)
        code.add_data(PUBLIC + folder.name + "/" + project)
        code.make_image().save(folder / path)
    return f'<a class="qr" href="{project}" download><img src="{path}" alt="{escape(label)}"></a>'


def answers(folder, title, code, entries):
    cards = []
    for key, name in entries:
        icon = qr(folder, key+".sjr", "Descarcă soluția pentru "+name)
        cards.append(f'<div><h3>{escape(name)}</h3>{icon}<small>{key}.sjr</small></div>')
    return f"""<section id="solutii" class="answers">
<h2>Soluții · {title}</h2>
{code}
<h3>Încearcă o cursă gata programată</h3>
<p>Salvează cursa ta. Apasă pe codul ales. În ScratchJr, apasă fundița și alege fișierul din Descărcări.</p>
<div class="answer-cards">{''.join(cards)}</div></section>"""


def tablet_intro(folder, key, characters, description, *, gallery=None, download=None):
    # The Android home and import controls are the same in all three tutorials.
    base = "../"+BUS+"/import/"
    pilot = (folder.parent/BUS/"import/index.html").read_text(encoding="utf-8")
    guide = pilot[pilot.index('<h2>Deschide scena'):pilot.index('<section class="trial">')].rstrip()
    for image in ["casuta.png", "fundita.png"]:
        guide = guide.replace('"'+image+'"','"'+base+image+'"')
    for image in ["descarcari.png", "proiect.png"]:
        guide = guide.replace('"'+image+'"','"import/'+image+'"')
    guide = (guide.replace("Autobuz.sjr",key+".sjr").replace("Autobuz-start",key+"-start")
             .replace("autobuzul galben",gallery or characters))
    return f"""<section class="start">
<img class="preview" src="scena-1.jpg" alt="{escape(description)}">
<div class="get"><h2>Apasă pe cod pentru scena cu {escape(characters)}</h2></div>
{qr(folder,"import/"+key+".sjr","Descarcă scena cu "+(download or characters))}</section>
{guide}"""


def taxi_intro(folder):
    return tablet_intro(folder, "Taxi", "Mara", "Mara așteaptă la copac. Taxiul pornește din stânga.",
                        gallery="mașina roșie", download="Mara la copac")
