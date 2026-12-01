"""Rebuild pupil downloads. Requires Pillow, resvg-py and qrcode.
Pass --stock PATH to an offline jfo8000/ScratchJr-Desktop checkout at STOCK_REV.
"""
import argparse
import hashlib
import io
import json
import re
import unicodedata
import zipfile
from collections import defaultdict
from html import escape
from pathlib import Path
from urllib.request import urlopen

from PIL import Image
import qrcode
import resvg_py

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "scratchjr/resurse"
STOCK_REV = "919482d724904a560d6c77dab06240341584c502"
STOCK_URL = f"https://raw.githubusercontent.com/jfo8000/ScratchJr-Desktop/{STOCK_REV}/"
PUBLIC = "https://scoalaaltfelexploratori.github.io/Pregatitoare1/scratchjr/resurse/"
WEB_EDITOR = "https://richiesamlie.github.io/ScratchJr-Desktop-Reborn/app/index.html"
WEB_PNG_LESSONS = range(5, 11)
WEB_PNG_CREDITS = {5: [
    ("Sonic (SEGA)", "Kenciby-on-fn", "https://scratch.mit.edu/projects/604694919/"),
    ("Mario (Nintendo)", "mightyguy11", "https://scratch.mit.edu/projects/17082527/"),
]}
SLUGS = "stafeta muzeu autobuz spectacol curier atelier fabrica submarin reciclare gradinar".split()
BACKDROPS = ["Parc", "Sala muzeului", "Drumul și plaja", "Scenă", "Laboratorul de robotică",
             "Atelierul", "Fabrica de roboți", "Fundul mării", "Stația de reciclare", "Sera"]
# One actor from each lesson is visible in the interactive library at its teaching size.
GUIDES = [("a", "Cui îi dau mingea?"), ("guard", "Eu păzesc muzeul!"),
          ("bus", "Cine urcă în autobuz?"), ("dir", "Eu dau semnalul!"),
          ("robot", "Duc piesele la Mario!"), ("robot", "Pregătesc atelierul!"),
          ("robot", "Montez un rover!"), ("robot", "Recuperez capsula!"),
          ("robot", "Sortez ambalajele!"), ("robot", "Ud plantele!")]
GROUPS = [(1, 2, 3, 4), (5, 6), (7, 8), (9, 10)]


def slug(value):
    ascii_name = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    return re.sub("[^a-z0-9]+", "-", ascii_name.lower()).strip("-")


def archive(destination, entries):
    with zipfile.ZipFile(destination, "w") as out:
        for name, data in entries.items():
            entry = zipfile.ZipInfo(name, date_time=(2026, 12, 1, 0, 0, 0))
            out.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED)


def stock_file(checkout, path):
    if checkout:
        return (checkout / path).read_bytes()
    with urlopen(STOCK_URL + path, timeout=40) as response:
        return response.read()


def sound_blocks(value):
    if isinstance(value, list):
        for item in value:
            yield from sound_blocks(item)
    elif isinstance(value, dict):
        if value.get("block") in ("playsnd", "playusersnd"):
            yield value["value"]
        for item in value.values():
            yield from sound_blocks(item)


def collect(n, key, stock):
    directory = ROOT / f"materiale/Lectia_{n:02}_ScratchJr"
    manifest = json.loads((directory / (key + ".json")).read_bytes())
    drawings, roles, samples, sounds = {}, defaultdict(list), {}, set()
    for project in manifest["projects"]:
        source = directory / ("solutii_" + key) / project["file"]
        if hashlib.sha256(source.read_bytes()).hexdigest() != project["sha256"]:
            raise ValueError(f"{source} differs from its manifest")
        with zipfile.ZipFile(source) as sjr:
            for scene in project["pages"]:
                def add(kind, filename):
                    key = (kind, filename)
                    if key in drawings:
                        return
                    member = f"project/{kind}/{filename}"
                    if member in sjr.namelist():
                        drawings[key] = sjr.read(member)
                    elif n <= 4:
                        drawings[key] = stock_file(stock, "src/app/svglibrary/" + filename)
                    else:
                        raise ValueError(f"Missing {member} in {source}")
                add("backgrounds", scene["background"])
                for actor in scene["sprites"]:
                    filename = actor["asset"]
                    add("characters", filename)
                    if actor["name"] not in roles[filename]:
                        roles[filename].append(actor["name"])
                    samples.setdefault(filename, actor)
                    sounds.update(sound_blocks(actor["scripts"]))
    return dict(number=n, key=key, title=manifest["title"], drawings=drawings,
                roles=roles, samples=samples, sounds=sorted(sounds))


def thumbnail(svg):
    image = Image.open(io.BytesIO(resvg_py.svg_to_bytes(svg_string=svg.decode("utf-8-sig"), width=240))).convert("RGBA")
    if image.getbbox() is None:
        raise ValueError("Empty asset thumbnail")
    image.thumbnail((180, 135), Image.Resampling.LANCZOS)
    return image


def png(image):
    buffer = io.BytesIO()
    image.save(buffer, "PNG")
    return buffer.getvalue()


def web_png_pack(lesson, files, credits):
    n = lesson["number"]
    stem = f"lectia-{n:02}-png"
    folder = OUT / stem
    folder.mkdir(exist_ok=True)
    entries, cards = {}, {"Decoruri": [], "Personaje": []}
    shared = []
    for (kind, asset), svg in lesson["drawings"].items():
        if kind == "characters":
            actor = lesson["samples"][asset]
            label, group = actor["name"], "Personaje"
            # Reborn adds uploaded costumes at half their pixel size on the stage.
            width = round(2 * actor["size"][0] * actor["scale"])
        else:
            label, group, width = BACKDROPS[n - 1], "Decoruri", 480
        filename = slug(label) + ".png"
        if kind == "characters" and len(lesson["roles"][asset]) > 1:
            label = " / ".join(lesson["roles"][asset])
            shared.append(f"{filename} — {label}")
        data = resvg_py.svg_to_bytes(svg_string=svg.decode("utf-8-sig"), width=width)
        (folder / filename).write_bytes(data)
        entries[f"{group}/{filename}"] = data
        cards[group].append(f'<a href="{filename}" download><img src="{filename}" alt=""><span>{escape(label)}</span></a>')
    for path, data in entries.items():
        files["PNG/" + path] = data
    instructions = ("Descarcă și extrage imaginile. Într-un proiect nou, apasă + sub personaje sau "
                    "pictograma peisaj pentru decor. În galerie apasă pictograma de import de lângă pensulă. "
                    "Alege fișierul PNG, selectează miniatura nouă și confirmă cu bifa.")
    notes = []
    if shared:
        notes.append("Pentru imaginile cu mai multe roluri, importă fișierul o dată. Alege-l din galerie de câte ori apare pe scenă și dă fiecărei copii numele din lecție.")
    if n == 7:
        notes.append("Bancul de probă apare mai îngust la import. Pentru a-l lărgi, selectează-l și rulează o dată blocul mov de mărire cu valoarea 5.")
    entries["Citeste-ma.txt"] = ("\n".join([lesson["title"], instructions, *notes, *shared, WEB_EDITOR, *credits])).encode("utf-8-sig")
    archive(OUT / (stem + ".zip"), entries)
    template = Path(__file__).with_name("web_png_resources.html.in").read_text(encoding="utf-8")
    sources = " · ".join(f'<a href="{url}">{escape(character)} de {escape(author)}</a>'
                         for character, author, url in WEB_PNG_CREDITS.get(n, []))
    for marker, value in {
        "TITLE": escape(lesson["title"]), "NUMBER": str(n), "TWO_DIGITS": f"{n:02}", "STEM": stem,
        "EDITOR": WEB_EDITOR, "BACKDROPS": "\n".join(cards["Decoruri"]), "ACTORS": "\n".join(cards["Personaje"]),
        "NOTES": "".join(f"<p>{escape(note)}</p>" for note in notes),
        "CREDITS": f'<footer class="site-footer">Costume din Scratch · {sources}</footer>' if sources else ""
    }.items():
        template = template.replace("{{" + marker + "}}", value)
    (folder / "index.html").write_text(template, "utf-8", newline="\n")


def resource_packs(lessons, stock):
    total = {}
    credits = {
        "Credite/ScratchJr-LICENSE.txt": stock_file(stock, "LICENSE"),
        "Credite/ScratchJr-TRADEMARKS.txt": stock_file(stock, "TRADEMARKS"),
    }
    sound_data = {s: stock_file(stock, "src/app/sounds/" + s) for lesson in lessons for s in lesson["sounds"]}
    for l in lessons:
        n = l["number"]
        files, index = {}, [f"Lecția {n} · {l['title']}", ""]
        for (kind, name), content in l["drawings"].items():
            if kind == "characters":
                names = l["roles"][name]
                title = name[:-4] if n <= 4 else slug(names[0])
                filename = f"Personaje/{title}.svg"
                description = ", ".join(names)
            else:
                title = name[:-4] if n <= 4 else slug(BACKDROPS[n - 1])
                filename = f"Decoruri/{title}.svg"
                description = BACKDROPS[n - 1] if n >= 5 else title
            if filename in files:
                raise ValueError(f"Duplicate export name {filename}")
            files[filename] = content
            index.append(f"{filename} — {description}")
        for sound in l["sounds"]:
            files["Sunete/" + sound] = sound_data[sound]
            index.append("Sunete/" + sound + " — sunet din ScratchJr")
        if n <= 4 or l["sounds"]:
            files.update(credits)
            index += ["", "Biblioteca ScratchJr Desktop (MIT). Licența și mărcile se găsesc în Credite/.",
                      f"https://github.com/jfo8000/ScratchJr-Desktop/tree/{STOCK_REV}/src/app"]
        if n in WEB_PNG_LESSONS:
            costume_credits = [f"{character}, costum de {author}: {url}" for character, author, url in WEB_PNG_CREDITS.get(n, [])]
            if costume_credits:
                index += ["", *costume_credits]
            web_png_pack(l, files, costume_credits)
            index += ["", "În editorul web folosește imaginile din folderul PNG. Importă decorul prin butonul peisaj și personajele prin +."]
        index += ["", "În ScratchJr pentru Android, deschide biblioteca .sjr de pe pagina cursului.",
                  "Apoi poți adăuga aceste imagini în proiecte noi. O imagine poate avea mai multe roluri.", PUBLIC]
        files["Citeste-ma.txt"] = "\n".join(index).encode("utf-8-sig")
        archive(OUT / f"lectia-{n:02}.zip", files)
        total.update({f"Lectia-{n:02}-{l['key']}/{file}": value for file, value in files.items()})
    archive(OUT / "toate-resursele.zip", total)


def native_library(lessons, thumbs):
    slides = {}
    art, previews = {}, {}
    cover = Image.new("RGBA", (160, 120), "#e8f3ec")
    for page_num, group in enumerate(GROUPS, 1):
        ids = []
        page = dict(textstartat=36, sprites=ids, layers=[], num=page_num)
        for column, n in enumerate(group):
            lesson = lessons[n - 1]
            for (kind, asset), data in lesson["drawings"].items():
                if n >= 5:
                    art[f"project/{kind}/{asset}"] = data
                    previews["project/thumbnails/" + Path(asset).stem + ".png"] = png(thumbs[asset])
                if kind != "characters":
                    continue
                actor = lesson["samples"][asset]
                featured = actor["id"] == GUIDES[n - 1][0]
                if n <= 4 and not featured:
                    continue
                if len(group) == 4:
                    x, y = 130 + (column % 2) * 220, 100 + (column // 2) * 146
                else:
                    x, y = 130 + column * 220, 184
                w, h = actor["size"]
                scale = actor["scale"]
                sprite_id = f"l{n}_{actor['id']}"
                program = [[["onclick", "null", 40, 20], ["say", GUIDES[n - 1][1], 113, 20]]] if featured else []
                page[sprite_id] = dict(id=sprite_id, name=actor["name"], type="sprite", md5=asset,
                    w=w, h=h, cx=w/2, cy=h/2, scale=scale, defaultScale=scale, homescale=scale,
                    xcoor=x, ycoor=y, homex=x, homey=y, shown=featured, homeshown=featured,
                    flip=False, homeflip=False, angle=0, speed=2, sounds=["pop.mp3"], scripts=program)
                ids.append(sprite_id)
                if featured:
                    page.setdefault("lastSprite", sprite_id)
                    if page_num == 1:
                        icon = thumbs[asset].copy()
                        icon.thumbnail((66, 51), Image.Resampling.LANCZOS)
                        cover.alpha_composite(icon, (40 + 80*(column%2) - icon.width//2, 30 + 60*(column//2) - icon.height//2))
        page["layers"] = sorted(ids, key=lambda i: page[i]["shown"])
        slides[f"page{page_num}"] = page
    image = png(cover)
    thumb_name = hashlib.md5(image).hexdigest() + ".png"
    project = dict(name="Biblioteca celor 10 lecții", version="iOSv01", deleted="NO", isgift="1",
                   thumbnail=dict(pagecount=len(slides), md5=thumb_name),
                   json=dict(pages=list(slides), currentPage="page1", **slides))
    previews["project/thumbnails/" + thumb_name] = image
    # Android looks up the thumbnail while processing each SVG; put PNGs first.
    archive(OUT / "biblioteca.sjr", {"project/data.json": json.dumps(project, ensure_ascii=False).encode(), **previews, **art})


def lesson_cards(lessons, thumbs):
    cards = []
    for lesson in lessons:
        n = lesson["number"]
        featured = next(a for a in lesson["samples"].values() if a["id"] == GUIDES[n-1][0])
        icon = thumbs[featured["asset"]]
        (OUT / f"lectia-{n:02}.png").write_bytes(png(icon))
        core = "m4" if n == 6 else "m3"
        base = f"../../materiale/Lectia_{n:02}_ScratchJr"
        roles = []
        for asset, names in lesson["roles"].items():
            roles.append(f"{', '.join(names)} ({asset[:-4]})" if n <= 4 else ", ".join(names))
        bgs = [name[:-4] if n <= 4 else BACKDROPS[n-1] for kind, name in lesson["drawings"] if kind == "backgrounds"]
        sound = "<p><strong>Sunet</strong> · Pop</p>" if lesson["sounds"] else ""
        web_link = (f'<a href="lectia-{n:02}-png/index.html">Imagini PNG pentru editorul web</a>'
                    if n in WEB_PNG_LESSONS else "")
        cards.append(f'''<li class="lesson-card" id="lectia-{n:02}">
<img src="lectia-{n:02}.png" width="90" height="72" style="object-fit:contain" alt="" loading="lazy">
<span class="lesson-number">Lecția {n:02}</span><h3>{escape(lesson["title"])}</h3>
<p>{"În biblioteca instalată în ScratchJr." if n <= 4 else 'Din <a href="#biblioteca">biblioteca pentru tabletă</a>.'}</p>
<details><summary>Ce găsesc în lecție?</summary><p><strong>Personaje și obiecte</strong> · {escape(" / ".join(roles))}</p>
<p><strong>Decoruri</strong> · {escape(", ".join(bgs))}</p>{sound}</details>
<div class="resources">{web_link}<a href="lectia-{n:02}.zip" download>Imaginile lecției · ZIP</a>
<a href="{base}/solutii_{lesson["key"]}/{core}.sjr" download>Puzzle cu cod · SJR</a>
<a href="{base}/index.html">Deschide lecția {n}</a></div></li>''')
    return "\n".join(cards)


def build(stock):
    OUT.mkdir(exist_ok=True, parents=True)
    lessons = [collect(n, key, stock) for n, key in enumerate(SLUGS, 1)]
    thumbs = {asset: thumbnail(data) for l in lessons for (_, asset), data in l["drawings"].items()}
    resource_packs(lessons, stock)
    native_library(lessons, thumbs)
    template = (Path(__file__).with_name("tablet_resources.html.in")).read_text(encoding="utf-8")
    (OUT / "index.html").write_text(template.replace("<!-- LESSONS -->", lesson_cards(lessons, thumbs)), encoding="utf-8", newline="\n")
    qrcode.make(PUBLIC).save(OUT / "cod-qr.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path)
    build(parser.parse_args().stock)
