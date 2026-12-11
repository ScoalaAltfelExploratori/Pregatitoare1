"""Inline the original ScratchJr program captures in the pupil sheets."""
from collections import defaultdict
from html import escape
import json
from math import ceil, floor
from pathlib import Path

from PIL import Image

from render_rehearsal_guide import WIDTHS as REHEARSAL_WIDTHS
from render_factory_guide import blockwidth

BLOCK_NAMES = {
    "onflag": "Steag", "onclick": "La atingere", "ontouch": "La ciocnire",
    "onmessage": "Primește", "message": "Trimite", "forward": "Dreapta",
    "back": "Stânga", "up": "Sus", "down": "Jos", "right": "Rotire dreapta",
    "left": "Rotire stânga", "hop": "Sari", "forever": "Repetă mereu",
    "home": "La poziția inițială", "show": "Arată", "hide": "Ascunde",
    "say": "Spune", "playsnd": "Sunet", "stopmine": "Stop", "wait": "Așteaptă",
    "gotopage": "Pagina", "setspeed": "Viteză", "grow": "Mărește",
    "shrink": "Micșorează", "same": "Mărime inițială",
}
VALUES = {"Red": "roșu", "Orange": "portocaliu", "Yellow": "galben", "Green": "verde",
          "Blue": "albastru", "Purple": "mov", "pop.mp3": "Pop", "null": "", None: ""}


def describe(block):
    if "repeat" in block:
        inner = " → ".join(describe(child) for child in block["body"])
        return f'Repetă {block["repeat"]} ({inner})'
    kind, value = block["block"], block["value"]
    if kind == "setspeed":
        value = ["lentă", "normală", "rapidă"][int(value)]
    else:
        value = VALUES.get(value, value)
    return f"{BLOCK_NAMES[kind]} {value}".strip()


def capture_regions(n, shots, key, page, actor, row, script, coverage):
    """Source rectangles are in the editor screenshot's native pixels."""
    ident = actor["id"]
    actions = script["actions"]
    width = 95 + 65 * len(actions)
    if n in (9, 10):
        parts = coverage[key, ident, row]
        if not parts:
            raise ValueError(f"Missing measured capture for {key}/{ident}/{row}")
        return [(shots / part["capture"], part["clip"]) for part in parts]
    if n == 5:
        return [(shots / f"{key}-{ident}-{row}.jpg", None)]
    if n == 2:
        name = f"{key}-{ident}"
        x = 630 if row == 2 else 30
        y = 643 if row == 1 else 548
        rect = (x, y, width, 100)
    elif n == 3:
        name = f"{key}_p{page}_{ident}"
        rect = (30, 548 + 95 * row, width, 100)
    elif n == 4:
        name = f"{key}_{ident}"
        rect = (30, 535, REHEARSAL_WIDTHS[key][ident], 115)
    elif n == 6:
        name = f"{key}_p{page}_{ident}"
        rect = (680 if row == 2 else 30, 548 if row == 0 else 643, width, 100)
    elif n == 7:
        name = f"{key}_{ident}"
        height = 120 if row else (100 if any(b.get("block") == "message" for b in actions) else 84)
        rect = (680 if row == 2 else 30, 630 if row else 548,
                95 + sum(blockwidth(b) for b in actions), height)
    elif n == 8:
        name = f"{key}-{ident}"
        x, y = actor["layout"][row]
        loop = any("repeat" in b for b in actions)
        rect = (x-10, y+512 if loop else y+528, 560 if loop else width, 116 if loop else 100)
    else:
        raise ValueError(f"Unknown capture layout for lesson {n}")
    return [(shots / (name + ".jpg"), rect)]


def screenshot(folder, source, rect, filename):
    with Image.open(source) as image:
        if rect is None:
            return (source.relative_to(folder).as_posix(), *image.size)
        x, y, w, h = rect
        box = (max(0, floor(x)), max(0, floor(y)), min(image.width, ceil(x+w)), min(image.height, ceil(y+h)))
        strip = image.crop(box)
        dest = folder / "blocuri" / filename
        dest.parent.mkdir(exist_ok=True)
        strip.save(dest, "WEBP", quality=92, method=5)
        return dest.relative_to(folder).as_posix(), *strip.size


def program_html(images, caption):
    strips = []
    for i, (src, width, height) in enumerate(images, 1):
        continuation = f'<small>Același fir · partea {i} din {len(images)}</small>' if len(images) > 1 else ""
        strips.append(f'{continuation}<div class="block-strip"><img src="{escape(src)}" loading="lazy" decoding="async" '
                      f'width="{width}" height="{height}" style="--readable:{round(width * .70)}px" alt=""></div>')
    return f'<figure class="block-program">{"".join(strips)}<figcaption>{escape(caption)}</figcaption></figure>'


def relay_examples(folder, shots):
    examples = json.loads((shots / "ghid.json").read_text(encoding="utf-8"))["examples"]
    result = {}
    for example in examples:
        parts = []
        for program in example["programs"] + example.get("ball", []):
            parts.append(f'<h3>{escape(program["character"])}</h3>')
            if program.get("empty"):
                parts.append(f'<p>{escape(program["caption"])}</p>')
                continue
            image = screenshot(folder, shots / program["file"], None, None)
            parts.append(program_html([image], program["caption"]))
        result[example["key"]] = "\n".join(parts)
    return result


def block_examples(folder, lesson):
    n = lesson["number"]
    project_name = lesson["project"]
    shots = folder / Path(lesson["image"]).parent
    if n == 1:
        return relay_examples(folder, shots)
    projects = json.loads((folder / (project_name + ".json")).read_text(encoding="utf-8"))["projects"]
    coverage = defaultdict(list)
    if n in (9, 10):
        for part in json.loads((folder / "verificare/pdf-capture-coverage.json").read_text(encoding="utf-8")):
            coverage[part["key"], part["actor"], part["script"]].append(part)
    # Identical stacks have the same appearance, regardless of the character.
    # Reuse the first capture so a tablet only downloads it once.
    cache = {}
    result = {}
    keys = {step["key"] for step in lesson["steps"]}
    for project in projects:
        key = project["key"]
        if key not in keys:
            continue
        parts = []
        for page_number, page in enumerate(project["pages"], 1):
            multiple = len(project["pages"]) > 1
            if multiple:
                if n == 3:
                    scene = {"Suburbs.svg": "Stația", "Park.svg": "Parcul", "BeachDay.svg": "Plaja"}[page["background"]]
                else:
                    scene = "Încărcarea" if page_number == 1 else "Atelierul"
                parts.append(f'<h3>Scena {page_number} · {scene}</h3>')
            heading = "h4" if multiple else "h3"
            for actor in page["sprites"]:
                if not actor["scripts"]:
                    continue
                parts.append(f'<{heading}>{escape(actor["name"])}</{heading}>')
                for row, script in enumerate(actor["scripts"]):
                    # The red page block contains a thumbnail of this project's
                    # destination, even when two scripts use the same page number.
                    has_thumbnail = any(b.get("block") == "gotopage" for b in script["actions"])
                    signature = (key if has_thumbnail else "", json.dumps(script, sort_keys=True))
                    if signature not in cache:
                        regions = capture_regions(n, shots, key, page_number, actor, row, script, coverage)
                        cache[signature] = [
                            screenshot(folder, src, rect, f'{key}-p{page_number}-{actor["id"]}-{row+1}-{i}.webp')
                            for i, (src, rect) in enumerate(regions, 1)
                        ]
                    caption = " → ".join(describe(b) for b in [script["trigger"], *script["actions"]])
                    parts.append(program_html(cache[signature], caption))
        result[key] = "\n".join(parts)
    if result.keys() != keys:
        raise ValueError(f"Missing projects in lesson {n}: {keys - result.keys()}")
    return result
