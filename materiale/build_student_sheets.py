"""Build the ten pupil handouts. Requires PyMuPDF, ReportLab, Pillow and Arial."""
import argparse
import io
import json
from html import escape
from pathlib import Path

import pymupdf as pdf
from PIL import Image
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

from student_block_captures import block_examples
from gallery_sizes import GRID_GUIDE, HOW_TO_SIZE, size_entries, size_list

ROOT = Path(__file__).resolve().parent
FONTS = Path("C:/Windows/Fonts")
W, H = A4
GREEN = "#16634b"
INK = "#183c35"

# Short captions for the screenshot pages whose old text addressed the whole
# class or described the teacher's demonstration. Block sequences stay intact.
CAPTIONS = {
    "Verifică: Resetează și rulează.": "Pornește din nou. Numără 4 pași împreună și încă 2 pentru pasă.",
    "După un singur steag, Pământul": "Apasă steagul o dată. Privește Pământul cum se rotește pe loc.",
    "Acasă pregătește startul.": "Pune Stânga 12 la întoarcere ca să vezi tot drumul paznicului.",
    "Atingem planeta după": "Atinge planeta abia după ce paznicul a ajuns la intrare.",
    "Exemplu posibil: excursie în parc": "Alege o destinație și câte un drum pentru fiecare copil. În exemplu, autobuzul oprește în parc.",
    "Mesajul albastru stă după bucla Mirei.": "Pune plicul albastru după cele două bătăi ale Mirei. Păstrează un singur program al Mirei care pornește la steag.",
    "În scena 2 mutăm resturile": "Mută resturile în atelier. În exemplu, robotul face 4 pași în sus, 8 la dreapta și 4 în jos.",
    "În scena 2 înlocuiește Sus 4": "Încearcă Sus 3 și Jos 3. Uită-te la marginea robotului când trece pe lângă fiecare rest.",
    "Roata dreaptă are viteză lentă.": "Urmărește roata dreaptă până la butuc. Apoi vezi cele două clipiri, roverul întreg și plecarea.",
    "Schimbăm numai proba farului": "Încearcă trei clipiri cu Pop. Poți alege alt ritm. Lasă farul stins când pleacă roverul.",
    "Montăm mai întâi roata": "Montează întâi roata stângă și apoi roata dreaptă.",
    "Dreapta primește MOV": "Trimite albastru roții stângi și mov celei drepte. Urmărește-le cum ajung pe rând.",
    "La rover: Repetă 2": "Pune cele două probe în ramă și plecarea după ramă. Numără toate cele șase clipiri.",
    "Stop dacă rulează, apoi Steag. Așteptăm": "Apasă steagul. Atinge următoarea săgeată după ce robotul s-a oprit.",
    "După 5 apăsări Dreapta": "Atinge de 5 ori Dreapta și de 5 ori Jos. Așteaptă să vezi capsula sub clește.",
    "Dificil, pentru toți:": "Lasă capsula pe platformă și mută robotul. Unde rămâne capsula?",
    "Pornim din M3. La verde": "La verde, dă viteză lentă robotului și capsulei. La mov, alege din nou viteza normală.",
    "Pornim separat din M3. După recuperare": "Ascunde săgețile când prinzi capsula. Pune pe un buton drumul de întoarcere și depunerea.",
    "Întoarcerea este pentru punctul": "Încearcă drumul din imagine. Dacă muți capsula, numără din nou pașii până la platformă.",
    "Programăm un ciclu complet": "Lasă sticla la plastic și adu robotul gol la locul de plecare.",
    "Adăugăm doza și hârtia": "Pornește următorul obiect după întoarcerea robotului. Privește ce a rămas în fiecare recipient.",
    "Pornim din M3. Hârtia": "Micșorează hârtia de două ori. Trimite galben după ce foaia încape în recipient.",
    "Pornim separat din M3. După primele": "Așteaptă trei obiecte, apoi atinge Golire. Urmărește ultima sticlă.",
    "Pornim separat din M3. Cu grila": "Pornește grila și mută indicatorul la 4. Du robotul direct de la A la B.",
    "Pornim separat din M3, cu trei": "Dă câte o porție în ordinea A, B, A. Reumple rezervorul și întoarce-te la B.",
}


def task_label(key, puzzle):
    if key == puzzle:
        return "Puzzle greu"
    if key == "creatie":
        return "Încearcă ideea ta"
    if key.startswith("r"):
        return "Rezerva " + key[1:]
    return "Pasul " + key[1:]


READY_SIZES = "Robotul și piesele au deja mărimea de lucru în scena de pornire, în biblioteca pentru tabletă și în imaginile PNG pentru browser."


def new_characters(lesson):
    n = lesson["number"]
    manifest = json.loads((ROOT / f"Lectia_{n:02}_ScratchJr" / (lesson["project"] + ".json")).read_bytes())
    projects = {p["key"]: p["pages"] for p in manifest["projects"]}
    seen = {}
    sizes = {}
    for step in lesson["steps"]:
        key = step["key"]
        sizes[key] = []
        for number, scene in enumerate(projects[key], 1):
            # The standalone cleaning solutions use page 1 for the workshop,
            # which is page 2 in the pupil's two-page starting project.
            if n == 6 and key in ("m2", "m3"):
                number = 2
            groups = {}
            for actor in scene["sprites"]:
                identity = (number, scene["background"], actor["id"])
                if seen.get(identity) != actor["position"]:
                    resize = n <= 4 and identity not in seen
                    groups.setdefault(resize, []).append(actor)
                seen[identity] = actor["position"]
            for resize, actors in groups.items():
                sizes[key].append((number if n == 6 or len(projects[key]) > 1 else None, actors, resize))
    return sizes


def actor_names(n):
    return {"a": "Iepurele A", "b": "Câinele B", "c": "Iepurele C"} if n == 1 else {}


def html_page(lesson, title, filename, puzzle, examples):
    n = lesson["number"]
    num = f"{n:02}"
    models = "solutii_" + lesson["project"]
    sizes = {}
    for key, scenes in new_characters(lesson).items():
        parts = []
        for number, added, resize in scenes:
            if number:
                parts.append(f"<p>Pagina {number} din ScratchJr</p>")
            parts.append(size_list(added, actor_names(n), "../../scratchjr/blocuri-marime", resize))
        sizes[key] = "".join(parts)
    if n <= 4:
        sizing = f"<p>{HOW_TO_SIZE}</p><p>{GRID_GUIDE}</p>" + sizes.pop("m1") + "<p>În scena de pornire descărcată, personajele sunt deja așezate și au mărimea potrivită.</p>"
    else:
        sizing = f"<p><b>La pregătire: 0 micșorări.</b> {READY_SIZES}</p><p>{GRID_GUIDE}</p>" + sizes.pop("m1")
    tasks = []
    for step in lesson["steps"]:
        key = step["key"]
        tasks.append(f'''<article class="sheet-step" id="{key}">
<p class="eyebrow">{task_label(key, puzzle)}</p><h2>{escape(step["title"])}</h2>
<p>{escape(step["action"])}</p>{sizes.get(key, "")}<p class="check">{escape(step["check"])}</p>
<details><summary>Arată-mi blocurile</summary>
<div class="block-examples">{examples[key]}</div>
<p class="sheet-links"><a href="{filename}#page={step["page"]}">Fișa PDF · p. {step["page"]}</a><a href="{models}/{key}.sjr" download>Exemplul · SJR</a></p></details></article>''')
    prev = f'<a rel="prev" href="../Lectia_{n-1:02}_ScratchJr/index.html">← Lecția {n-1}</a>' if n > 1 else ''
    nxt = f'<a rel="next" href="../Lectia_{n+1:02}_ScratchJr/index.html">Lecția {n+1} →</a>' if n < 10 else ''
    png = f'<a href="../../scratchjr/resurse/lectia-{num}-png/index.html">Imagini pentru browser · PNG</a>' if n >= 5 else ''
    return f'''<!doctype html>
<html lang="ro"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} · Fișa ta ScratchJr</title><link rel="stylesheet" href="../../site.css"><link rel="stylesheet" href="../../site-navigation.css"><link rel="stylesheet" href="../student-sheets.css"></head>
<body><a class="skip-link" href="#continut">Sari la fișă</a><div class="site-navigation"><nav aria-label="Secțiunile siteului"><a class="site-home" href="../../index.html">Școala altfel</a><a href="../../scratchjr/index.html">ScratchJr · 10 lecții</a><a href="../../robo/index.html">Robo · exerciții</a></nav></div>
<main id="continut"><header class="hero sheet-intro"><div><p class="eyebrow">ScratchJr · Lecția {n}</p><h1>{escape(title)}</h1><p class="intro">{escape(lesson["story"])}</p><a class="action" href="{filename}">Fișa cu blocuri · PDF</a></div>
<figure><img src="{lesson["image"]}" alt="{escape(lesson["alt"])}"></figure></header>
<section class="sheet-steps"><h2>Pregătește scena</h2><p>{escape(lesson["setup"])}</p>{sizing}<p class="sheet-links"><a href="{models}/start.sjr" download>Scena de pornire · SJR</a><a href="../../scratchjr/resurse/index.html#lectia-{num}">Imagini pentru tabletă</a>{png}</p>
{''.join(tasks)}
<p>Apasă căsuța ca să salvezi proiectul.</p></section>
<nav class="lesson-pager" aria-label="Navigare între lecții">{prev}<a href="../../scratchjr/index.html">Toate cele 10 lecții</a>{nxt}</nav>
<footer id="profesor"><a href="ghid-profesor.html">Ghidul profesorului</a></footer></main></body></html>
'''


def paragraph(c, text, x, top, width, size=13, bold=False, color=INK):
    style = ParagraphStyle("text", fontName="FisaBold" if bold else "Fisa",
                           fontSize=size, leading=size * 1.27, textColor=colors.HexColor(color))
    p = Paragraph(escape(text), style)
    _, height = p.wrap(width, H)
    p.drawOn(c, x, H - top - height)
    return top + height


def front_sections(lesson):
    base = [s for s in lesson["steps"] if s["key"].startswith("m")]
    extra = [s for s in lesson["steps"] if not s["key"].startswith("m")]
    return [base[:1], base[1:], extra] if lesson["number"] >= 3 else [base, extra]


def front_pages(folder, lesson, title, puzzle):
    stream = io.BytesIO()
    c = Canvas(stream, pagesize=A4, invariant=True)
    margin = 36
    width = W - margin * 2
    sizes = new_characters(lesson)
    def draw_sizes(top, key):
        for scene, added, resize in sizes.get(key, []):
            if scene:
                top = paragraph(c, f"Pagina {scene} din ScratchJr", margin, top, width, 11, True, GREEN) + 2
            entries = list(size_entries(added, actor_names(lesson["number"]), resize))
            column = width / 3
            for start in range(0, len(entries), 3):
                bottom = top
                for i, (name, position, instruction, image) in enumerate(entries[start:start+3]):
                    x = margin + i * column
                    offset = 37 if image else 0
                    if image:
                        c.drawImage(str(ROOT.parent / "scratchjr/blocuri-marime" / image),
                                    x, H-top-33, 33, 33, preserveAspectRatio=True, mask="auto")
                    line = paragraph(c, name, x+offset, top, column-offset-4, 11, True)
                    line = paragraph(c, position, x+offset, line, column-offset-4, 11)
                    if instruction:
                        line = paragraph(c, instruction, x+offset, line, column-offset-4, 10)
                    bottom = max(bottom, line)
                top = bottom + 6
        return top
    sections = front_sections(lesson)
    for page, steps in enumerate(sections, 1):
        y = paragraph(c, f'ScratchJr   /   Lecția {lesson["number"]}', margin, 28, width, 11, True, GREEN) + 10
        if page == 1:
            y = paragraph(c, title, margin, y, width, 23, True) + 13
            path = folder / lesson["image"]
            with Image.open(path) as im:
                iw, ih = im.size
            scale = min(155 / iw, 83 / ih)
            c.drawImage(str(path), W-margin-iw*scale, H-y-ih*scale, iw*scale, ih*scale)
            y = max(y + ih*scale, paragraph(c, lesson["story"], margin, y, width-189, 14)) + 12
            y = paragraph(c, "Pregătește scena", margin, y, width, 16, True, GREEN) + 3
            y = paragraph(c, lesson["setup"], margin, y, width) + 5
            if lesson["number"] <= 4:
                y = paragraph(c, HOW_TO_SIZE, margin, y, width, 12) + 4
                y = paragraph(c, GRID_GUIDE, margin, y, width, 12) + 4
                y = draw_sizes(y, "m1")
                y = paragraph(c, "În scena de pornire descărcată, personajele sunt deja așezate și au mărimea potrivită.", margin, y, width, 11) + 8
            else:
                y = paragraph(c, "La pregătire: 0 micșorări. " + READY_SIZES, margin, y, width, 12) + 8
                y = paragraph(c, GRID_GUIDE, margin, y, width, 12) + 4
                y = draw_sizes(y, "m1")
        elif page == len(sections):
            heading = "Continuă povestea" if any(s["key"] == "creatie" for s in lesson["steps"]) else "Mai ai timp?"
            y = paragraph(c, heading, margin, y, width, 24, True) + 12
        else:
            heading = "De la stație la plajă" if lesson["number"] == 3 else title
            y = paragraph(c, heading, margin, y, width, 24, True) + 12
        for step in steps:
            key = step["key"]
            label = task_label(key, puzzle)
            y = paragraph(c, f'{label} · {step["title"]}', margin, y, width, 16, True) + 3
            y = paragraph(c, step["action"], margin, y, width) + 3
            if key != "m1":
                y = draw_sizes(y, key)
            y = paragraph(c, step["check"], margin, y, width, 13, False, GREEN) + 4
            y = paragraph(c, f'Vezi blocurile la pagina {step["page"]}.', margin, y, width, 10, True, GREEN) + 14
        if page == len(sections):
            y = paragraph(c, "Întoarce-te în galerie cu butonul în formă de casă ca să-ți păstrezi proiectul.", margin, y+5, width)
        assert y < H-32, (title, page, y)
        paragraph(c, str(page), W-48, H-27, 24, 9)
        c.showPage()
    c.save()
    return pdf.open(stream=stream.getvalue(), filetype="pdf")


def clean_reference(page, new_number, lesson_number):
    # Preserve the embedded screenshots, vectors and block labels. Only the
    # publisher's header/footer and the specified editorial captions change.
    edits = []
    for block in page.get_text("blocks"):
        x, y, right, bottom, contents = block[:5]
        text = " ".join(contents.split())
        if y < 35:
            replacement = f"ScratchJr   /   Lecția {lesson_number}   /   Blocurile tale"
            if "SCENA " in text:
                scene = text.split("SCENA ")[1].split("/")[0].strip()
                replacement += f"   /   Scena {scene}"
        elif y > 805:
            replacement = str(new_number)
        else:
            replacement = next((v for k, v in CAPTIONS.items() if text.startswith(k)), None)
        if replacement is None:
            continue
        page.add_redact_annot(pdf.Rect(x, y, right, bottom), fill=False)
        if y < 35:
            rect = pdf.Rect(34, 20, W-34, 39)
        elif y > 805:
            rect = pdf.Rect(W-46, 812, W-17, 836)
        else:
            # Stay within the original column when a scene sits alongside it.
            rect = pdf.Rect(x, y, min(W-33, max(right+1, x+100)), bottom+3)
        edits.append((rect, replacement, 9.5 if 35 < y < 805 else 8))
    page.apply_redactions(images=0, graphics=0)
    for rect, text, size in edits:
        while page.insert_textbox(rect, text, fontsize=size, fontname="SheetArial",
                                  fontfile=str(FONTS/"arial.ttf"), color=(.10,.29,.24)) < 0:
            size -= .25
            if size < 7:
                raise ValueError(f"Caption does not fit: {text}")


def build_pdf(folder, n, lesson, title, puzzle, first, filename):
    steps = lesson["steps"]
    with pdf.open(folder / f"Ghid_profesor_Lectia_{n:02}.pdf") as source, front_pages(folder, lesson, title, puzzle) as dest:
        last = len(source) - (1 if n in (9,10) else 0)
        front_count = len(dest)
        dest.insert_pdf(source, from_page=first-1, to_page=last-1)
        for i in range(front_count, len(dest)):
            clean_reference(dest[i], i+1, n)
        for index, section in enumerate(front_sections(lesson)):
            sheet = dest[index]
            for step in section:
                matches = sheet.search_for(f'Vezi blocurile la pagina {step["page"]}.')
                assert len(matches) == 1, step["title"]
                sheet.insert_link({"kind": pdf.LINK_GOTO, "from": matches[0], "page": step["page"]-1})
        dest.set_toc([[1, title, 1], [1, "Alte provocări", front_count],
                      *[[1, s["title"], s["page"]] for s in steps]])
        dest.set_metadata({"title": title + " · Fișa ta ScratchJr", "author": "Școala altfel"})
        dest.subset_fonts()
        dest.save(folder / filename, garbage=4, deflate=True)


def build(web_only=False):
    for alias, file in [("Fisa", "arial.ttf"), ("FisaBold", "arialbd.ttf")]:
        pdfmetrics.registerFont(TTFont(alias, str(FONTS / file)))
    plans = json.loads((ROOT / "Plan_lectii_ScratchJr_60min.json").read_text(encoding="utf-8"))["lessons"]
    lessons = json.loads((ROOT / "fise_elev.json").read_text(encoding="utf-8"))
    for lesson, plan in zip(lessons, plans, strict=True):
        n = lesson["number"]
        assert n == plan["number"]
        folder = ROOT / f"Lectia_{n:02}_ScratchJr"
        filename = f"Fisa_elev_Lectia_{n:02}.pdf"
        puzzle = "m4" if n == 6 else "m3"
        steps = lesson["steps"]
        first = steps[0]["source_page"]
        for step in steps:
            step["page"] = len(front_sections(lesson)) + 1 + step["source_page"] - first
        title = plan["title"]
        if not web_only:
            build_pdf(folder, n, lesson, title, puzzle, first, filename)
        examples = block_examples(folder, lesson)
        (folder / "index.html").write_text(html_page(lesson, title, filename, puzzle, examples), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--web-only", action="store_true", help="Update the lesson pages and block captures only.")
    build(web_only=parser.parse_args().web_only)
