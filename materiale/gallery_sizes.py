"""Size instructions for a freshly added character from the built-in gallery."""
from html import escape
from math import isclose


def size_entries(sprites, names=None):
    groups = {}
    for sprite in sprites:
        # Stock gallery sprites start at 0.5. One block unit changes that by 0.05.
        scale = sprite["scale"]
        steps = round((0.5 - scale) * 20)
        if not isclose(0.5 - steps / 20, scale) or max(sprite["size"]) * scale < 36:
            raise ValueError(f'{sprite["name"]}: gallery block cannot produce {scale}')
        label = (names or {}).get(sprite["id"], sprite["name"])
        groups.setdefault(steps, []).append(label)
    for steps, labels in groups.items():
        block = "Micșorează" if steps > 0 else "Mărește"
        instruction = f"{block} {abs(steps)}" if steps else "0 micșorări"
        filename = None
        if steps:
            file = "shrink" if steps > 0 else "grow"
            filename = f"{file}-{abs(steps)}.png"
        yield ", ".join(labels), instruction, filename


def size_list(sprites, names=None, pictures="../../blocuri-marime"):
    items = []
    for label, instruction, filename in size_entries(sprites, names):
        image = f' <img src="{pictures}/{filename}" width="56" alt="" style="vertical-align:middle">' if filename else ""
        items.append(f"<li>{escape(label)} — <b>{instruction}</b>{image}</li>")
    return '<ul class="sizes">' + "".join(items) + "</ul>" if items else ""


HOW_TO_SIZE = ("Alege personajul în stânga. Trage blocul mov din poză în zona de programare și lasă-l singur, "
               "fără steag. Atinge cifra de sub bloc și scrie numărul din listă. "
               "Atinge blocul o singură dată, apoi trage-l înapoi în paletă. "
               "Fă asta doar când adaugi personajul din galerie.")
