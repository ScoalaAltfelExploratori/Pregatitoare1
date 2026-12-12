"""Size instructions for a freshly added character from the built-in gallery."""
from html import escape
from math import isclose


GRID_GUIDE = ("Pornește grila și trage personajul pe scenă. Numărul albastru de jos arată coloana, "
              "iar cel din stânga arată rândul. Rândul 1 este jos.")


def grid_position(sprite):
    # ScratchJr displays the cell containing the centre, on a 480 × 360 stage.
    x, y = sprite["position"]
    col, row = int(x // 24) + 1, 15 - int(y // 24)
    if not (1 <= col <= 20 and 1 <= row <= 15):
        raise ValueError(f'{sprite["name"]} is outside the numbered grid: {x}, {y}')
    return f"coloana {col}, rândul {row}"


def size_entries(sprites, names=None, resize=True):
    for sprite in sprites:
        label = (names or {}).get(sprite["id"], sprite["name"])
        position = grid_position(sprite)
        if not resize:
            yield label, position, "", None
            continue
        # Stock gallery sprites start at 0.5. One block unit changes that by 0.05.
        scale = sprite["scale"]
        steps = round((0.5 - scale) * 20)
        if not isclose(0.5 - steps / 20, scale) or max(sprite["size"]) * scale < 36:
            raise ValueError(f'{sprite["name"]}: gallery block cannot produce {scale}')
        block = "Micșorează" if steps > 0 else "Mărește"
        instruction = f"{block} {abs(steps)}" if steps else "0 micșorări"
        filename = None
        if steps:
            file = "shrink" if steps > 0 else "grow"
            filename = f"{file}-{abs(steps)}.png"
        yield label, position, instruction, filename


def size_list(sprites, names=None, pictures="../../blocuri-marime", resize=True):
    items = []
    for label, position, instruction, filename in size_entries(sprites, names, resize):
        image = f' <img src="{pictures}/{filename}" width="56" alt="" style="vertical-align:middle">' if filename else ""
        block = f" · <b>{instruction}</b>{image}" if instruction else ""
        items.append(f'<li>{escape(label)} — <span class="grid-position">{position}</span>{block}</li>')
    return '<ul class="sizes">' + "".join(items) + "</ul>" if items else ""


HOW_TO_SIZE = ("Alege personajul în stânga. Trage blocul mov din poză în zona de programare și lasă-l singur, "
               "fără steag. Atinge cifra de sub bloc și scrie numărul din listă. "
               "Atinge blocul o singură dată, apoi trage-l înapoi în paletă. "
               "Fă asta doar când adaugi personajul din galerie.")
