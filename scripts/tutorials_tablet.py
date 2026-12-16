"""Build the introductory taxi lesson, the nine tutorials and their ScratchJr solutions."""
from html import escape
from pathlib import Path
import importlib.util
import sys
from tutorial_missions import build_sequence, mission_catalog

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "materiale"))
from gallery_sizes import GRID_GUIDE, HOW_TO_SIZE, size_list

OUT = ROOT / "scratchjr" / "Tutorials"
spec = importlib.util.spec_from_file_location("scratchjr_export", ROOT / "materiale/Lectia_00_ScratchJr/build_pack.py")
sj = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sj)
sj.ROOT = OUT
b, script, repeat = sj.b, sj.script, sj.repeat
sj.ASSETS.update(Car2=(640,415), Bus=(600,319), School=(395,334), Girl1=(133,318), Boy2=(156,309),
                 Sun=(176,176), Moon=(204,204), Bat=(174,85), Frog=(195,166), Basketball=(96,96), Boat2=(488,425))


def flag(*actions):
    return script("onflag", *actions)


def receive(colour, *actions):
    return script("onmessage", *actions, color=colour)


def actor(key, asset, name, x, y, scale, *scripts):
    return sj.actor(key, asset, x, y, *scripts, scale=scale, name=name)


def page(background, *actors):
    return dict(background=background+".svg", sprites=actors)


def sun(night=False):
    actions = [b("down",2), b("hide")]
    if night:
        actions.append(b("gotopage",2))
    return actor("soare","Sun","Soare",300,48,.30,flag(*actions))


def greeting(conversation=False):
    dog = [flag(b("forward",4), b("say","Jucăm?") if conversation else b("say","Salut!"), b("message","Orange"))]
    reply = [b("say","Da!") if conversation else b("say","Bună!")]
    if conversation:
        reply.append(b("message","Blue"))
        dog.append(receive("Blue",b("say","Hai!")))
    return page("Park",actor("caine","Dog","Cățel",96,228,.30,*dog),
                actor("iepure","Rabbit","Iepure",288,228,.35,receive("Orange",*reply)))


activities = [
    dict(slug="drive-across-the-city", title="Cu autobuzul galben la școală", short="Autobuzul",
         goal="Du-i pe Ana și Dan la școală.",
         skill="Oprirea în stație și urcarea copiilor", official="Drive Across the City",
         setup="Apasă căsuța, apoi +. Alege cartierul. Adaugă autobuzul galben, fata, băiatul și școala. Ca să scoți pisica, ține apăsat pe ea și atinge crucea.",
         instruction="Alege autobuzul. Scrie 4 sub săgeata spre dreapta.",
         check="Apasă steagul. Oprește între Ana și Dan?",
         puzzle="După 2 pași, câți mai sunt până în stație?",
         answer="Încearcă două săgeți Dreapta 2. Pentru urcare, pune la loc Dreapta 4.",
         pages=[dict(background="Suburbs.svg", focus="autobuz", sprites=[
             actor("scoala","School","Școala",348,150,.35),
             actor("autobuz","Bus","Autobuzul",108,240,.20,flag(b("forward",4))),
             actor("ana","Girl1","Ana",187,192,.20), actor("dan","Boy2","Dan",222,192,.20)])],
         results={"puzzle":"Ana și Dan au coborât în fața școlii."}),
    dict(slug="run-a-race",title="Cine ajunge primul?",short="Cursa",skill="Viteza",official="Run a Race",
         goal="Ajută iepurele să câștige cursa de 6 pași.",
         setup="Alege parcul, cățelul și iepurele.",
         instruction="Pune blocul portocaliu de viteză după fiecare steag. Alege viteza mică pentru cățel și mare pentru iepure.",
         check="Apasă steagul. Unde e cățelul când termină iepurele?",
         puzzle="Cățelul cere revanșa. Cum îl faci să câștige?",
         answer="Schimbă vitezele între ele. Păstrează cei 6 pași.",
         pages=[page("Park",actor("caine","Dog","Cățel",84,168,.30,flag(b("setspeed",0),b("forward",6))),
                     actor("iepure","Rabbit","Iepure",84,264,.35,flag(b("setspeed",2),b("forward",6))))]),
    dict(slug="sunset",title="Soarele apune",short="Apusul",skill="Ascunde",official="Sunset",
         goal="Fă soarele să dispară când ajunge la apă.",
         setup="Alege plaja de zi și adaugă soarele.",
         instruction="Încearcă întâi Jos 2. Apoi adaugă blocul mov Ascunde.",
         check="Apasă steagul. Unde dispare soarele?",
         puzzle="Cum prelungești apusul fără să schimbi drumul?",
         answer="Pune viteza mică după steag.",
         pages=[page("BeachDay",sun())]),
    dict(slug="moonrise-after-sunset",title="După soare răsare luna",short="Luna",skill="Pagina următoare",official="Moonrise after Sunset",
         goal="După apus, ridică luna pe cer.",
         setup="Pe pagina 1 pune plaja și soarele. Apasă + sub pagini. Pe pagina 2 alege spațiul cu planeta cu inele și adaugă luna.",
         instruction="La soare, după Ascunde, pune blocul roșu cu poza paginii 2. Programează luna pe pagina 2.",
         check="Apasă steagul pe plajă. Se ridică luna singură?",
         puzzle="Cum oprești luna la jumătatea drumului?",
         answer="Schimbă Sus 4 în Sus 2 și pornește de pe plajă.",
         pages=[page("BeachDay",sun(True)),page("Space",actor("luna","Moon","Lună",300,192,.4,flag(b("up",4))))]),
    dict(slug="spooky-forest",title="Foșnet în pădure",short="Pădurea",skill="Două personaje, două acțiuni",official="Spooky Forest",
         goal="La un foșnet, liliacul zboară și broscuța se ascunde.",
         setup="Alege pădurea, liliacul și broscuța.",
         instruction="Pune câte un steag la fiecare. Fă broscuța să sară înainte să se ascundă.",
         check="Apasă steagul. Ce fac amândoi în același timp?",
         puzzle="Cum chemi liliacul înapoi cu o atingere?",
         answer="Adaugă la liliac un șir separat cu La atingere și Stânga 4.",
         pages=[page("Woods",actor("liliac","Bat","Liliac",108,96,.50,flag(b("forward",4))),
                     actor("broasca","Frog","Broscuță",264,258,.35,flag(b("hop",2),b("hide"))))]),
    dict(slug="dribble-a-basketball",title="Trei driblinguri",short="Baschet",skill="Repetă de un număr de ori",official="Dribble a Basketball",
         goal="Fă mingea să atingă podeaua de trei ori.",
         setup="Alege sala de sport și mingea de baschet.",
         instruction="Încearcă Jos 2 și Sus 2. Pune ambele săgeți în blocul portocaliu Repetă și scrie 3.",
         check="Apasă steagul. Unde se oprește mingea?",
         puzzle="Cum faci două driblinguri lente la aceeași înălțime?",
         answer="Pune viteza mică după steag și schimbă Repetă 3 în Repetă 2.",
         pages=[page("Gym",actor("minge","Basketball","Minge",240,216,.7,flag(repeat(3,b("down",2),b("up",2)))))]),
    dict(slug="dance-party",title="Dans până la semnal",short="Dans",skill="Sunet și repetare continuă",official="Dance Party",
         goal="Pornește dansul broscuței și oprește-l după trei ture.",
         setup="Alege teatrul și broscuța. Caută Pop la blocurile verzi.",
         instruction="Încearcă o tură cu Pop și două săgeți. La capăt, pune blocul roșu Repetă mereu.",
         check="La al treilea Pop, urmărește întoarcerea și apasă Stop.",
         puzzle="Cum se poate opri singură după trei ture?",
         answer="Scoate Repetă mereu. Pune Pop și ambele săgeți în Repetă 3.",
         pages=[page("Theatre",actor("broasca","Frog","Broscuță",216,240,.40,flag(b("playsnd","pop.mp3"),b("forward",2),b("back",2),b("forever"))))]),
    dict(slug="meet-and-greet",title="Ne întâlnim în parc",short="Salutul",skill="Un mesaj între personaje",official="Meet and Greet",
         goal="Cățelul salută. Cum află iepurele când să răspundă?",
         setup="Alege parcul, cățelul și iepurele.",
         instruction="Scrie „Salut!” în balonul mov. Alege portocaliu sub ambele plicuri. Cățelul trimite plicul închis, iepurele îl primește pe cel deschis.",
         check="Apasă steagul. Cine spune „Bună!”?",
         puzzle="Cum faci iepurele să sară înainte de salut?",
         answer="Pune Sari 2 între plic și balon.",
         pages=[greeting()]),
    dict(slug="conversation",title="Vii la joacă?",short="Dialogul",skill="Două culori, trei replici",official="Conversation",
         goal="Dă-le cățelului și iepurelui trei replici pe rând.",
         setup="Alege parcul cu cei doi prieteni sau refă scena pe o pagină nouă.",
         instruction="După „Da!”, iepurele trimite albastru. La cățel, începe un șir nou cu plicul albastru deschis.",
         check="Apasă steagul și citiți pe roluri. Cine vorbește de două ori?",
         puzzle="Cum îi dai iepurelui ultima replică după „Hai!”?",
         answer="Trimite verde după „Hai!”. La iepure, adaugă un șir cu plicul verde deschis și „La minge!”.",
         pages=[greeting(True)]),
]

SOURCE = "https://www.scratchjr.org/teach/activities"
LICENSE = "https://creativecommons.org/licenses/by-sa/4.0/"
LABELS = {"onflag":"Steag verde", "down":"Jos", "up":"Sus", "forward":"Dreapta", "back":"Stânga",
          "hide":"Ascunde", "hop":"Sări", "playsnd":"Pop", "forever":"Repetă mereu", "gotopage":"Mergi la pagina",
          "onmessage":"Primește", "message":"Trimite", "say":"Spune", "setspeed":"Viteză"}
LABELS.update(onclick="La atingere", wait="Așteaptă", show="Arată")
VALUES = {"Orange":"portocaliu", "Blue":"albastru", "Green":"verde", "Yellow":"galben"}


def caption(cmd):
    if "repeat" in cmd:
        body = " → ".join(caption(c) for c in cmd["body"])
        return f'Repetă de {cmd["repeat"]} ori ({body})'
    kind, value = cmd["block"], cmd["value"]
    if kind == "setspeed":
        value = ["mică","medie","mare"][value]
    if kind == "say":
        value = f"«{value}»"
    if value in ("null","pop.mp3"):
        return LABELS[kind]
    return f"{LABELS[kind]} {VALUES.get(value, value)}"


def frame(title, prefix, body, footer):
    page_title = f"{title} · Tutoriale ScratchJr" if prefix else "Tutoriale ScratchJr"
    current = '' if prefix else ' aria-current="page"'
    return f'''<!doctype html>
<html lang="ro"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(page_title)}</title><link rel="stylesheet" href="{prefix}tutorials.css"></head>
<body><a class="skip" href="#continut">Sari la conținut</a>
<header class="bar"><nav aria-label="Navigare"><a href="{prefix}../../index.html">Școala altfel</a><a href="{prefix}../index.html">Curs ScratchJr</a><a href="{prefix}index.html"{current}>Tutoriale</a></nav></header>
<main id="continut">{body}</main><footer>{footer}</footer></body></html>
'''


def folder(i):
    return f'{i+1:02d}-{activities[i]["slug"]}'


TAXI_FOLDER = "00-cu-taxiul"
TAXI_TITLE = "Prima cursă cu taxiul"


def taxi_grid(file, description):
    return f'''<figure class="scene setup"><a href="{file}" aria-label="Mărește captura: {description}"><img src="{file}" width="1240" height="946" alt="{description}"></a></figure>'''


def build_taxi():
    to_tree, to_cabin = b("forward", 5), b("forward", 8)
    back_to_tree, back_to_start = b("back", 8), b("back", 5)
    board = [b("down", 2), b("hide")]
    def arrive(move):
        return [move, b("show"), b("up", 3)]
    def send(color):
        return b("message", color)
    def winter(taxi, mara, luca=None):
        cast = [actor("taxi", "Car2", "Taxi", 60, 194, .20, *taxi),
                actor("mara", "Girl1", "Mara", 157, 146, .20, *mara)]
        if luca is not None:
            cast.append(actor("luca", "Boy2", "Luca", 401, 146, .20, *luca))
        return page("Winter", *cast)

    # The first stop is manual. Later the taxi signals each stop in sequence.
    tap_board = script("onclick", *board)
    pickup = flag(to_tree)
    first = winter([pickup], [tap_board])
    pages = [first]
    sj.export(dict(name=f"Lecția 0 - {TAXI_TITLE}", short="Taxi", thumbnail_title="LECTIA 0",
                   path=f"{TAXI_FOLDER}/solutie.sjr", pages=pages), gallery_defaults=True)
    mara_exit = receive("Blue", *arrive(to_cabin))
    mara_auto = [receive("Orange", *board), mara_exit]
    outward = [to_tree, send("Orange"), to_cabin, send("Blue")]
    bring_luca = [back_to_tree, send("Green"), back_to_start]
    luca_exit = receive("Green", *arrive(back_to_tree))
    calls = [script("onclick", *board, b("wait", 5), send("Yellow")), luca_exit]
    routes = [
        ("jumatate", "2. Mara coboară la cabană",
         "Adaugă câte un șir nou la taxi și la Mara. Plicul albastru îi spune Marei când să coboare.",
         "Apasă steagul. La copac, atinge-o pe Mara. După ce urcă, atinge taxiul.",
         winter([pickup, script("onclick", to_cabin, send("Blue"))], [tap_board, mara_exit])),
        ("atelier", "3. O singură pornire",
         "Unește cele două drumuri ale taxiului. Între ele, pune plicul portocaliu închis. La Mara, înlocuiește degetul cu plicul portocaliu deschis.",
         "Apasă doar steagul. Urcă Mara singură la copac?",
         winter([flag(*outward)], mara_auto)),
        ("retur", "4. Taxiul se întoarce gol",
         "După plicul albastru, adaugă o pauză de o secundă (Așteaptă 10). Întoarce taxiul în două etape.",
         "Până la copac sunt 8 pași. Câți mai sunt până la plecare?",
         winter([flag(*outward, b("wait", 10), back_to_tree, back_to_start)], mara_auto)),
        ("puzzle", "5. Puzzle greu · Schimb de pasageri",
         "Luca vrea să ajungă de la cabană la copac. Adaugă băiatul cu bluza galbenă.",
         "La taxi, înlocuiește pauza cu plicul galben ca să urce Luca. Trimite plicul verde la copac ca să coboare.",
         winter([flag(*outward, send("Yellow"), *bring_luca)], mara_auto,
                [receive("Yellow", *board), luca_exit])),
        ("rezerva-1", "Rezerva 1 · Luca pleacă la comandă",
         "Luca încă își pune mănușile. Mută întoarcerea taxiului într-un șir separat. Acum Luca trimite plicul galben când e gata.",
         "Apasă steagul. După ce coboară Mara, atinge-l pe Luca.",
         winter([flag(*outward), receive("Yellow", *bring_luca)], mara_auto, calls)),
        ("rezerva-2", "Rezerva 2 · Semnalul de la cabană",
         "Fă taxiul să claxoneze de două ori la cabană. Pune sunetul Pop și pauza în blocul Repetă.",
         "Atinge-l pe Luca după al doilea claxon.",
         winter([flag(*outward, repeat(2, b("playsnd", "pop.mp3"), b("wait", 5))),
                 receive("Yellow", *bring_luca)], mara_auto, calls)),
    ]
    cards = []
    saved_images = {}
    for key, title, action, check, scene in routes:
        model = [scene]
        sj.export(dict(name="Taxi - " + title.split(" · ")[-1], short="Taxi", thumbnail_title="LECTIA 0",
                       path=f"{TAXI_FOLDER}/{key}.sjr", pages=model), gallery_defaults=True)
        examples = program_figures(model, saved_images, key+"-")
        photo = ""
        if key in ("jumatate", "puzzle"):
            result = "Mara a coborât la cabană." if key == "jumatate" else "Mara la cabană, Luca la copac și taxiul la plecare."
            photo = f'<figure class="scene setup"><img loading="lazy" src="{key}-sosire.jpg" width="480" height="360" alt="{result}" data-result></figure>'
        grid = ""
        if key == "puzzle":
            start = taxi_grid("grila-luca.png", "Luca lângă cabană, la coloana 17 și rândul 9")
            grid = size_list(scene["sprites"][-1:]) + f'<div class="taxi-stops"><div><b>La plecare</b>{start}</div><div><b>La final</b>{photo}</div></div>'
            photo = ""
        cards.append(f'''<article class="taxi-ride" id="{key}" data-model="{key}"><h2>{escape(title)}</h2>
<p>{escape(action)}</p>{grid}<p>{escape(check)}</p>
{examples}{photo}<a href="{key}.sjr" download>Exemplu (.sjr)</a></article>''')
    body = f'''
<div class="kicker">Lecția 0 · 60 min <a class="jump" href="Fisa_tutorial_00.pdf">Fișa PDF</a></div><h1>{TAXI_TITLE}</h1>
<p class="lead">Mara așteaptă la copac. Du-o cu taxiul până la cabană.</p>
<div class="work taxi-setup"><div><h2>Pregătește scena</h2><ol class="steps">
<li>Apasă căsuța, apoi <b>+</b>. Alege decorul de iarnă cu cabana. Adaugă mașina roșie și fata cu fustă mov.</li>
<li>Pentru fiecare, trage blocul mov <b>Micșorează</b> fără steag. Scrie <b>6</b>, atinge blocul o singură dată și pune-l înapoi în paletă.</li>
<li>Pornește grila și așază personajele. Citește coloana jos și rândul în stânga.</li>
</ol>{size_list(first["sprites"])}</div>{taxi_grid("grila-pornire.png", "Pozițiile de plecare ale taxiului și ale Marei pe grilă")}</div>
<article class="taxi-ride" id="pornire"><h2>1. Ia-o pe Mara de la copac</h2>
<p>Alege taxiul în stânga și unește blocurile. Apoi fă la fel pentru Mara.</p>
{program_figures(pages, {})}
<p>Apasă steagul. Când taxiul oprește la copac, atinge-o pe Mara ca să urce.</p>
<figure class="scene setup"><img src="mara-in-taxi.jpg" width="480" height="360" alt="Mara a urcat în taxi la copac."></figure>
<p>Înainte de fiecare probă, apasă săgeata de revenire de sus.</p>
<a href="solutie.sjr" download>Exemplu (.sjr)</a></article>
{''.join(cards)}
<p>Apasă căsuța ca să salvezi cursa.</p>
<nav class="turn" aria-label="Parcurs"><a href="../index.html">← Toate tutorialele</a><a href="../{folder(0)}/index.html">{activities[0]["title"]} →</a></nav>'''
    credit = f'După <a href="{SOURCE}/drive-across-the-city">Drive Across the City</a>, DevTech Research Group, Boston College. <a href="{LICENSE}">CC BY-SA 4.0</a>.'
    (OUT / TAXI_FOLDER / "index.html").write_text(frame(TAXI_TITLE, "../", body, credit), encoding="utf-8")


def program_figures(pages, saved_images, prefix=""):
    examples = []
    for p, scene in enumerate(pages, 1):
        for sprite in scene["sprites"]:
            strips = []
            for n, s in enumerate(sprite["scripts"], 1):
                label = " → ".join(caption(c) for c in [s["trigger"], *s["actions"]])
                filename = f'{prefix}p{p}-{sprite["id"]}-{n}.png'
                filename = saved_images.setdefault((p,sprite["id"],label),filename)
                strips.append(f'<figure class="strip" data-sprite="p{p}_{sprite["id"]}" data-strip="{n}"><img loading="lazy" src="{filename}" alt=""><figcaption>{escape(label)}</figcaption></figure>')
            page_number = f' · Pagina {p}' if len(pages) > 1 else ''
            if strips:
                examples.append(f'<section class="actor"><h3>{sprite["name"]}{page_number}</h3>{"".join(strips)}</section>')
    return "".join(examples)


BUS_STEPS = {
    "atelier": [
        ("autobuz", 1, 3, "Anunță oprirea", "După Dreapta 4, adaugă plicul închis. Alege portocaliu din săgeata de sub el.",
         "Autobuzul oprește în stație. Copiii încă așteaptă."),
        ("ana", 1, 2, "Ana vine la ușă", "La Ana, leagă plicul deschis portocaliu de Jos 2.",
         "Ana ajunge lângă autobuz. Dan rămâne pe trotuar."),
        ("ana", 1, 3, "Ana urcă", "Adaugă blocul mov Ascunde.",
         "Ana se vede până la ușă, apoi dispare în autobuz."),
        ("dan", 1, 3, "Urcă și Dan", "Pune-i lui Dan aceleași blocuri ca Anei.",
         "Amândoi vin la ușă. La sfârșit, trotuarul e gol."),
    ],
    "puzzle": [
        ("autobuz", 1, 4, "Condu până la școală", "La autobuz, pune Dreapta 6 după plicul portocaliu.",
         "Autobuzul ajunge la școală. Copiii sunt încă înăuntru."),
        ("autobuz", 1, 5, "Anunță sosirea", "După Dreapta 6, trimite albastru.",
         "Autobuzul oprește. Nimeni nu coboară încă."),
        ("ana", 2, 3, "Ana apare la ușă", "La Ana, începe un șir cu plicul albastru deschis. Cât e ascunsă, Ana parcurge cei 6 pași ai autobuzului.",
         "Ana se vede la ușa autobuzului, în fața școlii."),
        ("ana", 2, 4, "Ana ajunge la intrare", "După Arată, adaugă săgeata în sus și scrie 3.",
         "Ana iese din autobuz și se oprește la intrarea în școală."),
        ("dan", 2, 4, "Coboară și Dan", "Adaugă și la Dan șirul albastru al Anei.",
         "La stație urcă doi copii. La școală îi vezi pe amândoi la intrare."),
    ],
}


def bus_walkthrough(key, pages):
    sprites = {s["id"]: s for s in pages[0]["sprites"]}
    items = []
    for number, (actor_id, strip, count, title, action, result) in enumerate(BUS_STEPS[key], 1):
        sprite = sprites[actor_id]
        script = sprite["scripts"][strip - 1]
        sequence = [script["trigger"], *script["actions"]][:count]
        label = " → ".join(caption(block) for block in sequence)
        name = f"pas-{key}-{number}"
        items.append(f'''<li data-actor="p1_{actor_id}" data-strip="{strip}" data-count="{count}">
<h4>{escape(title)}</h4><p>{escape(action)}</p>
<img class="step-blocks" src="{name}.png" loading="lazy" alt="{escape(sprite["name"] + ' · ' + label)}">
<figure class="scene setup"><img src="{name}.jpg" width="480" height="360" loading="lazy" alt=""><figcaption>{escape(result)}</figcaption></figure></li>''')
    trial = '<p>După fiecare pas, apasă săgeata de revenire, apoi steagul.</p>' if key == "atelier" else ""
    return trial + '<ol class="bus-steps">' + ''.join(items) + '</ol>'


def scene_sizes(number, sprites, count):
    heading = f"<h4>Pagina {number} din ScratchJr</h4>" if count > 1 else ""
    return heading + size_list(sprites)


def render_activity(i, a, missions):
    saved_images = {}
    examples = program_figures(a["pages"], saved_images)
    mission_cards = []
    for key, label, mission, pages in missions:
        blocks = program_figures(pages, saved_images, key+"-")
        new_scenes = {number for number, _ in mission.actors}
        new_scenes.update(range(len(pages)-len(mission.pages)+1, len(pages)+1))
        layout = "".join(f'<figure class="scene setup"><img loading="lazy" data-page="{number}" src="{key}-scena-{number}.jpg" width="480" height="360" alt="Pozițiile de pornire pentru {escape(mission.title)}, pagina {number}"><figcaption>Așezarea personajelor · pagina {number}</figcaption></figure>' for number in sorted(new_scenes))
        if key in a.get("results", {}):
            layout += f'<figure class="scene setup"><img loading="lazy" src="{key}-sosire.jpg" data-result width="480" height="360" alt=""><figcaption>{escape(a["results"][key])}</figcaption></figure>'
        instructions = ""
        added_by_page = {}
        for number, actor in mission.actors:
            added_by_page.setdefault(number, []).append(actor)
        for number in range(len(pages)-len(mission.pages)+1, len(pages)+1):
            added_by_page[number] = pages[number-1]["sprites"]
        added = "".join(scene_sizes(number, actors, len(pages)) for number, actors in added_by_page.items())
        if a["slug"] == "drive-across-the-city" and key in BUS_STEPS:
            instructions = bus_walkthrough(key, pages)
        mission_cards.append(f'''<article class="mission" id="{key}">
<h3><span>{label}</span> {escape(mission.title)}</h3><p>{escape(mission.task)}</p>
{added}{instructions}
<p class="target">{escape(mission.check)}</p>
<div data-model="{key}">{layout}{blocks}
<a href="{key}.sjr" download>Exemplu (.sjr)</a></div></article>''')
    images = ''.join(f'<figure class="scene"><img src="scena-{p}.jpg" width="480" height="360" alt="Scena de pornire pentru {escape(a["title"])}{f", pagina {p}" if len(a["pages"]) > 1 else ""}">'+
                     (f'<figcaption>Pagina {p}</figcaption>' if len(a["pages"]) > 1 else '')+'</figure>' for p in range(1,len(a["pages"])+1))
    instruction = escape(a["instruction"])
    controls = ''
    if i == 0:
        buttons = [('setbkg','Alege decorul'),('personaj','Adaugă personaj'),('grid','Arată grila'),('go','Pornește')]
        controls = '<ul class="controls" aria-label="Butoane în editor">' + ''.join(
            f'<li><img src="buton-{key}.png" alt="">{label}</li>' for key,label in buttons) + '</ul>'
    previous = f'<a href="../{folder(i-1)}/index.html">← {activities[i-1]["title"]}</a>' if i else f'<a href="../{TAXI_FOLDER}/index.html">← {TAXI_TITLE}</a>'
    following = f'<a href="../{folder(i+1)}/index.html">{activities[i+1]["title"]} →</a>' if i+1<len(activities) else '<a href="../../../materiale/Lectia_01_ScratchJr/index.html">Lecția 1 · Cursa cu ștafetă →</a>'
    jump = '<a href="#atelier">Urcarea</a> · <a href="#puzzle">Coborârea</a>' if a["slug"] == "drive-across-the-city" else '<a href="#atelier">Atelier și puzzle</a>'
    body = f'''
<div class="kicker">Tutorial {i+1} din 9</div><h1>{a["title"]}</h1><p class="lead">{a["goal"]}</p>
<p class="jump">{jump} · <a href="#rezerva-1">Dacă mai ai timp</a> · <a href="Fisa_tutorial_{i+1:02}.pdf">Fișa PDF</a></p>

<div class="work"><div><h2>Pregătește scena</h2><p>{a["setup"]}</p>{controls}<p>{HOW_TO_SIZE}</p><p>{GRID_GUIDE}</p>{''.join(scene_sizes(number, scene["sprites"], len(a["pages"])) for number, scene in enumerate(a["pages"], 1))}</div><div>{images}</div></div>
<div class="help"><p>{instruction}</p>{examples}<p>{a["check"]}</p>
<a href="solutie.sjr" download>Exemplu (.sjr)</a></div>
<section class="challenge"><h2>Prima provocare</h2><p>{a["puzzle"]}</p><p>{a["answer"]}</p></section>
<section class="workshop">
{"".join(mission_cards[:2])}{"".join(mission_cards[2:])}</section>
<nav class="turn" aria-label="Parcurs">{previous}{following}</nav>'''
    credit = f'Adaptare în română după <a href="{SOURCE}/{a["slug"]}">{escape(a["official"])}</a>, DevTech Research Group, Boston College. <a href="{LICENSE}">CC BY-SA 4.0</a>.'
    return frame(a["title"], "../", body, credit)


def render_menu():
    entries = [(TAXI_FOLDER, "Lecția 0 · 60 min", TAXI_TITLE, "De la primul drum la o cursă cu opriri")]
    entries.extend((folder(i), f"Tutorial {i+1}", a["title"], a["skill"]) for i, a in enumerate(activities))
    cards = ''.join(f'''<li><a class="card" href="{path}/index.html"><img loading="lazy" src="{path}/scena-1.jpg" width="480" height="360" alt=""><div><span class="kicker">{label}</span><h2>{title}</h2><p>{skill}</p></div></a></li>''' for path, label, title, skill in entries)
    body = f'''
<h1 class="visually-hidden">Tutoriale ScratchJr</h1>
<ol class="cards">{cards}</ol>
<p><a href="../../materiale/Lectia_01_ScratchJr/index.html">Lecția 1 · Cursa cu ștafetă →</a></p>'''
    return frame("Tutoriale ScratchJr", "", body, f'După cele nouă <a href="{SOURCE}">activități oficiale ScratchJr</a> ale DevTech Research Group, Boston College. Adaptări în română și provocări pentru clasă, <a href="{LICENSE}">CC BY-SA 4.0</a>.')


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    build_taxi()
    catalog = mission_catalog(sj)
    for i, a in enumerate(activities):
        dest = OUT / folder(i)
        dest.mkdir(exist_ok=True)
        sj.export(dict(name=f'Tutorial {i+1} - {a["title"]}', short=a["short"], thumbnail_title=f'TUTORIAL {i+1}',
                       path=folder(i)+'/solutie.sjr', pages=a["pages"]), gallery_defaults=True)
        missions = list(build_sequence(a["pages"], catalog[a["slug"]]))
        for key, label, mission, pages in missions:
            sj.export(dict(name=f'Tutorial {i+1} - {mission.title}', short=label, thumbnail_title=f'TUTORIAL {i+1}',
                           path=f'{folder(i)}/{key}.sjr', pages=pages), gallery_defaults=True)
        (dest / "index.html").write_text(render_activity(i,a,missions),encoding="utf-8")
    (OUT / "index.html").write_text(render_menu(),encoding="utf-8")
