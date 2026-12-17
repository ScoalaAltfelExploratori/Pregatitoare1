"""Build the pupil pages and print their inline programs with Playwright and Edge."""
import argparse
import json
import subprocess
from html import escape
from pathlib import Path

from pypdf import PdfReader

from student_block_captures import block_examples
from gallery_sizes import GRID_GUIDE, HOW_TO_SIZE, size_list

ROOT = Path(__file__).resolve().parent


def task_label(key, puzzle):
    if key == puzzle:
        return "Puzzle greu"
    if key == "creatie":
        return "Încearcă ideea ta"
    if key.startswith("r"):
        return "Rezerva " + key[1:]
    return "Pasul " + key[1:]


READY_SIZES = "Robotul și piesele au deja mărimea potrivită."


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
                # Some starter projects preload hidden parts for later steps.
                if not actor.get("shown", True) and not actor["scripts"]:
                    continue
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
            project_page = 1 if n == 6 and key in ("m2", "m3") else number or 1
            parts.append(size_list(added, actor_names(n), "../../scratchjr/blocuri-marime",
                                   resize, grid=(key, project_page)))
        sizes[key] = "".join(parts)
    if n <= 4:
        sizing = f"<p>{HOW_TO_SIZE}</p><p>{GRID_GUIDE}</p>" + sizes.pop("m1") + "<p>În proiectul de pornire, personajele sunt deja pregătite.</p>"
    else:
        sizing = f"<p><b>0 micșorări.</b> {READY_SIZES}</p><p>{GRID_GUIDE}</p>" + sizes.pop("m1")
    tasks = []
    for step in lesson["steps"]:
        key = step["key"]
        previews = []
        if n in (1, 5):
            shots = Path(lesson["image"]).parent
            for phase, label in [("transport", "Pe drum"), ("final", "La final")]:
                path = shots / f"{key}-{phase}.jpg"
                if (ROOT / f"Lectia_{num}_ScratchJr" / path).exists():
                    previews.append(f'<figure><img src="{path.as_posix()}" alt="{escape(step["title"])}" loading="lazy"><figcaption>{label}</figcaption></figure>')
        scenes = '<div class="step-scenes">' + "".join(previews) + '</div>' if previews else ""
        tasks.append(f'''<article class="sheet-step" id="{key}">
<p class="eyebrow">{task_label(key, puzzle)}</p><h2>{escape(step["title"])}</h2>
<p>{escape(step["action"])}</p>{sizes.get(key, "")}<p class="check">{escape(step["check"])}</p>
{scenes}<div class="block-examples">{examples[key]}</div>
<p class="sheet-links"><a href="{filename}#page={step["page"]}">PDF · p. {step["page"]}</a><a href="{models}/{key}.sjr" download>Exemplu (.sjr)</a></p></article>''')
    prev = f'<a rel="prev" href="../Lectia_{n-1:02}_ScratchJr/index.html">← Lecția {n-1}</a>' if n > 1 else ''
    nxt = f'<a rel="next" href="../Lectia_{n+1:02}_ScratchJr/index.html">Lecția {n+1} →</a>' if n < 10 else ''
    png = f'<a href="../../scratchjr/resurse/lectia-{num}-png/index.html">Imagini pentru browser · PNG</a>' if n >= 5 else ''
    return f'''<!doctype html>
<html lang="ro"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} · Fișa ta ScratchJr</title><link rel="stylesheet" href="../../site.css"><link rel="stylesheet" href="../../site-navigation.css"><link rel="stylesheet" href="../student-sheets.css"></head>
<body><a class="skip-link" href="#continut">Sari la fișă</a><div class="site-navigation"><nav aria-label="Secțiunile siteului"><a class="site-home" href="../../index.html">Școala altfel</a><a href="../../scratchjr/index.html">ScratchJr · 10 lecții</a><a href="../../robo/index.html">Robo · exerciții</a></nav></div>
<main id="continut"><header class="hero sheet-intro"><div><p class="eyebrow">ScratchJr · Lecția {n}</p><h1>{escape(title)}</h1><p class="intro">{escape(lesson["story"])}</p><a class="action" href="{filename}">Fișa PDF</a></div>
<figure><img src="{lesson["image"]}" alt="{escape(lesson["alt"])}"></figure></header>
<section class="sheet-steps"><h2>Pregătește scena</h2><p>{escape(lesson["setup"])}</p>{sizing}<p class="sheet-links"><a href="{models}/start.sjr" download>Scena de pornire · SJR</a><a href="../../scratchjr/resurse/index.html#lectia-{num}">Imagini pentru tabletă</a>{png}</p>
{''.join(tasks)}
<p>Apasă căsuța ca să salvezi proiectul.</p></section>
<nav class="lesson-pager" aria-label="Navigare între lecții">{prev}<a href="../../scratchjr/index.html">Toate cele 10 lecții</a>{nxt}</nav>
</main></body></html>
'''


def step_pages(path, steps):
    reader = PdfReader(path)
    pages = {}

    def visit(entries):
        for entry in entries:
            if isinstance(entry, list):
                visit(entry)
            else:
                pages[entry.title] = reader.get_destination_page_number(entry) + 1

    visit(reader.outline)
    for step in steps:
        step["page"] = pages[step["title"]]


def build(web_only=False):
    plans = json.loads((ROOT / "Plan_lectii_ScratchJr_60min.json").read_bytes())["lessons"]
    lessons = json.loads((ROOT / "fise_elev.json").read_bytes())
    for lesson, plan in zip(lessons, plans, strict=True):
        n = lesson["number"]
        assert n == plan["number"]
        folder = ROOT / f"Lectia_{n:02}_ScratchJr"
        filename = f"Fisa_elev_Lectia_{n:02}.pdf"
        puzzle = "m4" if n == 6 else "m3"
        examples = block_examples(folder, lesson)

        if not web_only:
            # Print links are omitted from the PDF. Resolve their actual page
            # numbers from the browser's heading outline after pagination.
            for step in lesson["steps"]:
                step["page"] = 1
            preview = html_page(lesson, plan["title"], filename, puzzle, examples)
            subprocess.run(["node", ROOT.parent / "scripts/print_tutorials.cjs", "--lesson", str(n)],
                           input=preview.encode("utf-8"), check=True)
        step_pages(folder / filename, lesson["steps"])
        html = html_page(lesson, plan["title"], filename, puzzle, examples)
        (folder / "index.html").write_text(html, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--web-only", action="store_true", help="Reuse the page numbers in the published PDFs.")
    build(web_only=parser.parse_args().web_only)
