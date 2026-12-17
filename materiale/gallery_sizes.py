"""Size instructions for a freshly added character from the built-in gallery."""
from html import escape
from math import isclose


GRID_GUIDE = "Pornește grila. Citește coloana jos și rândul în stânga."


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


def size_list(sprites, names=None, pictures="../../blocuri-marime", resize=True, *, grid=None):
    items = []
    entries = size_entries(sprites, names, resize)
    for sprite, (label, position, instruction, filename) in zip(sprites, entries, strict=True):
        image = f' <img src="{pictures}/{filename}" width="56" alt="" style="vertical-align:middle">' if filename else ""
        block = f" · <b>{instruction}</b>{image}" if instruction else ""
        capture = ""
        if grid:
            stage, page = grid
            actor = f'p{page}_{sprite["id"]}'
            src = f"grile/{stage}-{actor}.jpg"
            alt = escape(f"{label} pe grilă, {position}")
            if not sprite.get("shown", True):
                block += ' <small>Ascuns la pornire</small>'
            capture = (f'<a class="grid-picture" href="{src}" data-actor="{actor}" aria-label="Mărește imaginea cu {alt}">'
                       f'<img src="{src}" loading="lazy" width="1240" height="946" alt="{alt}"></a>')
        items.append(f'<li>{escape(label)} — <span class="grid-position">{position}</span>{block}{capture}</li>')
    style = "sizes placements" if grid else "sizes"
    return f'<ul class="{style}">' + "".join(items) + "</ul>" if items else ""


HOW_TO_SIZE = ("Când adaugi un personaj, trage blocul mov din poză fără steag. "
               "Scrie numărul indicat, atinge blocul o singură dată și pune-l înapoi în paletă.")
