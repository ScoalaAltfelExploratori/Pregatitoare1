"""Build the introductory taxi lesson, the nine tutorials and their ScratchJr solutions."""
from html import escape
from pathlib import Path
import importlib.util
from tutorial_missions import build_sequence, mission_catalog

ROOT = Path(__file__).resolve().parents[1]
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
    return actor("soare","Sun","Soare",300,48,.32,flag(*actions))


def greeting(conversation=False):
    dog = [flag(b("forward",4), b("say","Jucăm?") if conversation else b("say","Salut!"), b("message","Orange"))]
    reply = [b("say","Da!") if conversation else b("say","Bună!")]
    if conversation:
        reply.append(b("message","Blue"))
        dog.append(receive("Blue",b("say","Hai!")))
    return page("Park",actor("caine","Dog","Cățel",96,228,.32,*dog),
                actor("iepure","Rabbit","Iepure",288,228,.36,receive("Orange",*reply)))


activities = [
    dict(slug="drive-across-the-city", title="Cu autobuzul galben la școală", short="Autobuzul",
         goal="Ana și Dan așteaptă pe trotuar. Tu conduci autobuzul școlar. Unde oprești ca să-i iei?",
         skill="Oprirea în stație și urcarea copiilor", official="Drive Across the City",
         setup="Apasă căsuța, apoi +. Alege cartierul de la butonul cu peisaj. Din + de sub personaje adaugă autobuzul galben, o fată, un băiat și școala. Ca să scoți pisica, ține degetul pe ea și atinge crucea.",
         steps=["Pornește grila. Pune autobuzul în stânga, pe stradă. Dacă e prea mare, atinge blocul mov Micșorează.",
                "Numără patru pătrățele spre dreapta de la mijlocul autobuzului. Acolo e stația. Pune copiii unul lângă altul, cu două rânduri mai sus decât autobuzul. Așază școala la încă șase pătrățele spre dreapta, ca în poză.",
                "Atinge poza autobuzului. Folosește aceleași două blocuri ca la taxi: steagul verde și săgeata spre dreapta. De data asta, scrie 4 sub săgeată.",
                "Apasă steagul verde de sus. Unde s-a oprit autobuzul?"],
         check="Ana și Dan ar trebui să fie chiar lângă autobuz.",
         puzzle="Șoferul vede de departe stația. Fă-l să meargă întâi două pătrățele și apoi să ajungă lângă copii. Cât mai are de mers?",
         answer="Mai are două pătrățele. Încearcă Dreapta 2 și încă un Dreapta 2. Apoi pune la loc Dreapta 4, ca în pozele pentru urcare.",
         pages=[dict(background="Suburbs.svg", focus="autobuz", sprites=[
             actor("scoala","School","Școala",348,150,.36),
             actor("autobuz","Bus","Autobuzul",108,240,.22,flag(b("forward",4))),
             actor("ana","Girl1","Ana",187,192,.20), actor("dan","Boy2","Dan",222,192,.20)])],
         results={"puzzle":"Ana și Dan au coborât în fața școlii."}),
    dict(slug="run-a-race",title="Cine ajunge primul?",short="Cursa",skill="Viteza",official="Run a Race",
         goal="Cursa are șase pătrățele. Cum îl faci pe iepure să ajungă primul?",
         setup="Într-un proiect nou, alege parcul. Pornește grila și aliniază cățelul și iepurele la start, în stânga.",
         steps=["La cățel, leagă steagul de săgeata spre dreapta și scrie 6.",
                "Între steag și săgeată pune blocul portocaliu pentru viteză. Alege viteza mică. Fă același drum pentru iepure, cu viteza mare.",
                "Atinge steagul de sus o singură dată. Urmărește iepurele. Unde e cățelul când iepurele trece linia?"],
         check="Iepurele a ajuns primul. Lasă și cățelul să termine. Sunt iar unul sub altul?",
         puzzle="Cățelul cere revanșa. Cum îl faci să câștige pe aceeași pistă?",
         answer="Dă-i cățelului viteza mare și iepurelui viteza mică. Lasă cifra 6 la amândoi.",
         pages=[page("Park",actor("caine","Dog","Cățel",84,168,.32,flag(b("setspeed",0),b("forward",6))),
                     actor("iepure","Rabbit","Iepure",84,264,.34,flag(b("setspeed",2),b("forward",6))))]),
    dict(slug="sunset",title="Soarele apune",short="Apusul",skill="Ascunde",official="Sunset",
         goal="Fă soarele să dispară acolo unde marea întâlnește cerul.",
         setup="Alege plaja de zi și adaugă soarele. Așază mijlocul lui la două pătrățele deasupra mării.",
         steps=["Atinge poza soarelui. Pune steagul, apoi săgeata în jos cu cifra 2. Pornește. A ajuns la apă?",
                "Caută blocul mov Ascunde. Lipește-l după săgeată și apasă din nou steagul.",
                "Apasă căsuța ca să păstrezi plaja. La următoarea întâlnire vom avea nevoie de ea."],
         check="Poți urmări soarele până la apă înainte să dispară?",
         puzzle="Cum faci apusul să dureze mai mult pe același drum de două pătrățele?",
         answer="Îți amintești cățelul din cursă? Pune după steag blocul lui de viteză mică. Lasă apoi Jos 2 și Ascunde.",
         pages=[page("BeachDay",sun())]),
    dict(slug="moonrise-after-sunset",title="După soare răsare luna",short="Luna",skill="Pagina următoare",official="Moonrise after Sunset",
         goal="Când apune soarele, fă luna să răsară.",
         setup="Deschide plaja cu apusul. Ai nevoie de șirul Steag → Jos 2 → Ascunde. Dacă ai făcut și răsăritul și vrei să-l păstrezi, fă acest șir pe o plajă nouă.",
         steps=["Apasă + sub paginile din dreapta. Pentru pagina 2 alege decorul cu planeta cu inele. Pune luna jos, în dreapta planetei.",
                "La lună leagă steagul de săgeata în sus și pune 4. Apoi atinge poza paginii 1 și alege soarele.",
                "După Ascunde pune blocul roșu cu poza paginii 2. Apasă steagul de sus cât ești pe plajă."],
         check="Ridică degetul de pe tabletă și privește. După apus, se văd stelele și începe să urce luna?",
         puzzle="Vrei o poză cu luna la jumătatea drumului. După câte pătrățele o oprești?",
         answer="La lună schimbă Sus 4 în Sus 2. Întoarce-te pe pagina 1 și pornește de la apus.",
         pages=[page("BeachDay",sun(True)),page("Space",actor("luna","Moon","Lună",300,192,.4,flag(b("up",4))))]),
    dict(slug="spooky-forest",title="Foșnet în pădure",short="Pădurea",skill="Două personaje, două acțiuni",official="Spooky Forest",
         goal="Se aude un foșnet. Liliacul își ia zborul, iar broscuța sare în ascunzătoare. Poți porni amândouă animalele de la același steag?",
         setup="Alege pădurea. Pune liliacul sus în stânga și broscuța jos, aproape de mijloc.",
         steps=["Atinge poza liliacului. Pune un steag și patru pași spre dreapta.",
                "Atinge acum poza broscuței. După steagul ei pune Sări 2, apoi blocul mov Ascunde.",
                "Roagă un coleg să urmărească liliacul. Tu uită-te la broscuță. Apasă steagul de sus."],
         check="Ce a văzut colegul tău? Ce a făcut broscuța chiar înainte să dispară?",
         puzzle="Liliacul a ieșit din copac. Cum îl chemi înapoi cu o atingere?",
         answer="Începe încă un șir la liliac. Pune degetul galben și patru pași spre stânga. După zbor, atinge liliacul de pe scenă.",
         pages=[page("Woods",actor("liliac","Bat","Liliac",108,96,.48,flag(b("forward",4))),
                     actor("broasca","Frog","Broscuță",264,258,.37,flag(b("hop",2),b("hide"))))]),
    dict(slug="dribble-a-basketball",title="Trei driblinguri",short="Baschet",skill="Repetă de un număr de ori",official="Dribble a Basketball",
         goal="Lasă mingea să atingă podeaua de trei ori, apoi prinde-o la înălțimea de unde a pornit.",
         setup="Alege sala de sport și mingea de baschet. Lasă două pătrățele sub minge până la locul unde vrei să lovească podeaua.",
         steps=["Încearcă un dribling. La minge pune Steag → Jos 2 → Sus 2. A ajuns iar la mâna ta?",
                "Ia blocul portocaliu Repetă și lipește-l de steag. Pune ambele săgeți înăuntru: întâi Jos, apoi Sus.",
                "Scrie 3 sub Repetă. Pornește și numără cu voce tare de fiecare dată când mingea atinge podeaua."],
         check="Unde e mingea când ai ajuns cu numărătoarea la trei?",
         puzzle="Acum fă doar două driblinguri, mai încet. Mingea trebuie să urce la fel de sus. Ce schimbi?",
         answer="Pune viteza mică după steag și scrie 2 sub Repetă. Lasă ambele săgeți la 2.",
         pages=[page("Gym",actor("minge","Basketball","Minge",240,216,.7,flag(repeat(3,b("down",2),b("up",2)))))]),
    dict(slug="dance-party",title="Dans până la semnal",short="Dans",skill="Sunet și repetare continuă",official="Dance Party",
         goal="La fiecare Pop, broscuța face doi pași la dreapta și doi înapoi. Tu îi dai semnalul să se oprească.",
         setup="Alege teatrul și pune broscuța în mijlocul scenei. Găsești sunetul Pop la blocurile verzi.",
         steps=["Încearcă o tură. La broscuță pune Steag → Pop → Dreapta 2 → Stânga 2.",
                "La capăt lipește blocul roșu Repetă mereu, cel cu săgeata rotundă. Pornește și bate din palme când auzi Pop.",
                "După trei ture, atinge butonul roșu Stop de sus."],
         check="La fiecare Pop, broscuța pornește iar din mijlocul scenei. Ai reușit să o oprești acolo?",
         puzzle="Cum faci broscuța să se oprească singură după trei ture?",
         answer="Scoate blocul roșu de la capăt. Pune Repetă 3 după steag, ca la baschet. Așază în el sunetul și ambele săgeți.",
         pages=[page("Theatre",actor("broasca","Frog","Broscuță",216,240,.42,flag(b("playsnd","pop.mp3"),b("forward",2),b("back",2),b("forever"))))]),
    dict(slug="meet-and-greet",title="Ne întâlnim în parc",short="Salutul",skill="Un mesaj între personaje",official="Meet and Greet",
         goal="Cățelul îl vede pe iepure în parc. Se apropie și spune «Salut!». Cum află iepurele că e rândul lui să vorbească?",
         setup="Alege parcul. Pune cățelul în stânga. De la el numără opt pătrățele spre dreapta și așază acolo iepurele, la aceeași înălțime.",
         steps=["La cățel pune Steag → Dreapta 4. Adaugă balonul mov Spune, atinge textul din el și scrie «Salut!».",
                "După balon pune plicul închis din grupa galbenă. Atinge săgeata de sub plic și alege portocaliu.",
                "La iepure pune plicul deschis de aceeași culoare și un balon cu «Bună!». Apasă steagul."],
         check="Citește salutul cățelului. Cine răspunde?",
         puzzle="Cum faci iepurele să sară înainte să spună «Bună!»?",
         answer="La iepure pune Sări 2 chiar între plic și balon. Pornește întâlnirea de la steag.",
         pages=[greeting()]),
    dict(slug="conversation",title="Vii la joacă?",short="Dialogul",skill="Două culori, trei replici",official="Conversation",
         goal="Cățelul întreabă «Jucăm?», iepurele răspunde «Da!», iar cățelul spune «Hai!».",
         setup="Deschide parcul în care s-au salutat. Dacă vrei să păstrezi jocul cu mingea, alege un parc nou. Pune iepurele la opt pătrățele în dreapta cățelului.",
         steps=["Lasă cățelul să meargă patru pași, să spună «Jucăm?» și să trimită portocaliu. La iepure, după plicul deschis portocaliu, pune balonul «Da!».",
                "După «Da!», iepurele trimite albastru. Fă-i cățelului un șir nou cu plicul deschis albastru și balonul «Hai!».",
                "Alege cu un coleg cine citește cățelul și cine citește iepurele. Apasă steagul și spuneți replicile când apar."],
         check="Ai citit toate cele trei replici? Cine a vorbit de două ori?",
         puzzle="Iepurele mai are ceva de spus: «La minge!». Cum îi dai cuvântul după «Hai!»?",
         answer="După «Hai!» cățelul trimite verde. Fă un șir nou la iepure cu plicul deschis verde și balonul «La minge!».",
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


def build_taxi():
    pages = [page("Winter", actor("taxi", "Car2", "Taxi", 216, 170, .18, flag(b("forward", 6))))]
    sj.export(dict(name=f"Lecția 0 - {TAXI_TITLE}", short="Taxi", thumbnail_title="LECTIA 0",
                   path=f"{TAXI_FOLDER}/solutie.sjr", pages=pages))
    right3, left3 = b("forward", 3), b("back", 3)
    right6, left6 = b("forward", 6), b("back", 6)
    pause = b("wait", 10)
    outward = [right3, pause, right3]
    round_trip = [*outward, pause, left3, pause, left3]
    express = [right6, pause, left6]
    routes = [
        ("jumatate", "2. Doar până la copac",
         "Al doilea pasager coboară la copacul de la jumătatea drumului. Arată copacul pe grilă. Schimbă doar cifra de sub săgeată.",
         "După câte pătrățele oprești dacă drumul întreg are șase?", [flag(right3)]),
        ("atelier", "3. Ia un pasager de la copac",
         "La copac te așteaptă cineva care merge la cabană. Păstrează prima săgeată. Adaugă ceasul portocaliu Așteaptă și scrie 10 pentru o secundă. Apoi adaugă săgeata care te duce până la cabană.",
         "Încearcă și 20 pe ceas. Ce durează mai mult? Se schimbă locul unde ajungi? Pune ceasul la loc pe 10 pentru cursa următoare.", [flag(*outward)]),
        ("retur", "4. Adu taxiul înapoi",
         "Pasagerul coboară la cabană. Adaugă o pauză la capătul șirului. Taxiul se întoarce apoi la plecare cu o singură săgeată. Alege sensul și numără pătrățelele.",
         "Pune degetul sub locul de plecare. Taxiul revine în dreptul lui?", [flag(*outward, pause, left6)]),
        ("puzzle", "5. Puzzle greu · Cine a rămas la copac?",
         "La întoarcere te așteaptă încă un pasager la copac. Păstrează drumul până la cabană. Schimbă returul ca să oprești o secundă la copac, să iei pasagerul și să-l duci la locul de plecare.",
         "Pornește o singură dată. Taxiul trebuie să stea la copac de două ori: o dată la dus și o dată la întors.", [flag(*round_trip)]),
        ("rezerva-1", "Rezerva 1 · Taxi la comandă",
         "Un pasager se grăbește. Când taxiul e la plecare, vrea să-l atingă și să meargă direct la cabană. Fă un al doilea șir cu blocul galben cu degetul. Lasă-i o secundă să coboare, apoi vino înapoi.",
         "Încearcă ambele comenzi. De la steag oprești la copac. La atingere treci pe lângă el.", [flag(*round_trip), script("onclick", *express)]),
        ("rezerva-2", "Rezerva 2 · Două curse pentru două familii",
         "La plecare așteaptă două familii și încape doar una în taxi. Fă două curse directe la o singură atingere. În șirul cu degetul, prinde tot drumul dus–întors în blocul portocaliu Repetă și alege de câte ori.",
         "Atinge taxiul o dată. Numără sosirile la cabană. După a doua familie, taxiul trebuie să fie iar la plecare.",
         [flag(*round_trip), script("onclick", repeat(2, *express))]),
    ]
    cards = []
    saved_images = {}
    for key, title, action, check, programs in routes:
        model = [page("Winter", {**pages[0]["sprites"][0], "scripts": programs})]
        sj.export(dict(name="Taxi - " + title.split(" · ")[-1], short="Taxi", thumbnail_title="LECTIA 0",
                       path=f"{TAXI_FOLDER}/{key}.sjr", pages=model))
        examples = program_figures(model, saved_images, key+"-")
        cards.append(f'''<article class="mission" id="{key}"><h3>{escape(title)}</h3><p>{escape(action)}</p><p class="target">{escape(check)}</p>
<details data-model="{key}"><summary>Arată-mi blocurile</summary>{examples}<a href="{key}.sjr" download>Descarcă exemplul (.sjr)</a></details></article>''')
    body = f'''
<div class="kicker">Lecția 0 · Pe tabletă · 60 de minute</div><h1>{TAXI_TITLE}</h1>
<p class="lead">A nins! Pasagerul vrea să ajungă la cabană. Îl duci cu taxiul roșu?</p>
<div class="work"><div><h2>Pregătește taxiul</h2><ol class="steps">
<li>Apasă căsuța, apoi <b>+</b> pentru un proiect nou. Atinge peisajul de sus, alege iarna cu cabana și apasă bifa.</li>
<li>Apasă <b>+</b> sub personaje. Alege mașina roșie și apasă bifa. Pornește grila și așază taxiul pe zăpadă, la șase pătrățele în stânga cabanei.</li>
</ol><h2>1. Prima cursă la cabană</h2><ol class="steps">
<li>Atinge poza mașinii din stânga. Din grupa galbenă trage jos blocul cu steagul verde.</li>
<li>Din grupa albastră ia săgeata spre dreapta. Lipește-o de steag, atinge cifra de sub ea și scrie <b>6</b>.</li>
<li>Arată unde crezi că vei opri. Apasă steagul verde de sus. Ai ajuns la cabană?</li>
</ol></div><figure class="scene"><img src="scena-1.jpg" width="480" height="360" alt="Taxiul roșu pe zăpadă, cu cabana în dreapta"></figure></div>
<details class="help"><summary>Arată-mi blocurile</summary>{program_figures(pages, {})}
<a href="solutie.sjr" download>Descarcă exemplul (.sjr)</a></details>
<section class="workshop"><h2>Mai departe pe același drum</h2>
<p>Păstrează blocurile de la cursa dinainte. Înainte de fiecare probă, apasă săgeata de revenire de sus ca să aduci taxiul la plecare.</p>
{''.join(cards[:4])}
<h2>Dacă mai ai timp</h2>{''.join(cards[4:])}</section>
<p>Apasă căsuța ca să salvezi cursa. La autobuz vei folosi aceleași două blocuri ca să oprești în stație.</p>
<details class="help schedule" id="plan"><summary>Pentru profesor · Planul orei</summary>
<ul><li><b>0–8 min.</b> Așezați taxiul pe zăpadă. Verificați pe grilă distanța până la cabană.</li>
<li><b>8–16 min.</b> Construiți prima cursă. Fiecare copil arată locul de sosire înainte să apese steagul.</li>
<li><b>16–23 min.</b> Găsiți jumătatea drumului. Copiii schimbă cifra, pornesc și verifică oprirea la copac.</li>
<li><b>23–34 min.</b> Adăugați oprirea pentru pasager. Încercați ceasul la 10 și la 20. Alegeți o secundă pentru cursele următoare.</li>
<li><b>34–43 min.</b> Programați returul de la cabană. Un copil urmărește pe grilă locul de unde a plecat taxiul.</li>
<li><b>43–55 min.</b> Toți încearcă puzzle-ul cu două opriri la copac. Dacă se blochează, cereți-le să arate mai întâi doar drumul de întoarcere. Cine termină încearcă rezervele în ordine.</li>
<li><b>55–60 min.</b> Un copil conduce, altul anunță opririle. Salvați cu butonul în formă de casă și regăsiți proiectul în galerie.</li></ul></details>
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
        ("autobuz", 1, 3, "Anunță oprirea", "Alege autobuzul. După Dreapta 4, lipește blocul cu plicul închis (Trimite). Din săgeata de sub plic, alege portocaliu.",
         "Autobuzul oprește în stație. Copiii încă așteaptă."),
        ("ana", 1, 2, "Ana vine la ușă", "Alege Ana. Începe cu plicul deschis portocaliu (Primește). Lipește săgeata în jos și scrie 2.",
         "Ana ajunge lângă autobuz. Dan rămâne pe trotuar."),
        ("ana", 1, 3, "Ana urcă", "La capătul șirului Anei, pune blocul mov Ascunde.",
         "Ana se vede până la ușă, apoi dispare în autobuz."),
        ("dan", 1, 3, "Urcă și Dan", "Alege Dan. Fă-i și lui șirul cu plicul deschis portocaliu, Jos 2 și Ascunde.",
         "Amândoi vin la ușă. La sfârșit, trotuarul e gol."),
    ],
    "puzzle": [
        ("autobuz", 1, 4, "Condu până la școală", "Alege autobuzul. După plicul portocaliu, lipește încă o săgeată spre dreapta. Scrie 6.",
         "Autobuzul ajunge la școală. Copiii sunt încă înăuntru."),
        ("autobuz", 1, 5, "Anunță sosirea", "Lipește încă un plic Trimite după Dreapta 6. Alege albastru pentru sosirea la școală.",
         "Autobuzul oprește. Nimeni nu coboară încă."),
        ("ana", 2, 3, "Ana apare la ușă", "Alege Ana. Începe un șir separat cu plicul deschis albastru. Pune Dreapta 6, apoi blocul mov Arată. Cât e ascunsă, Ana străbate același drum ca autobuzul.",
         "Ana se vede la ușa autobuzului, în fața școlii."),
        ("ana", 2, 4, "Ana ajunge la intrare", "După Arată, adaugă săgeata în sus și scrie 3.",
         "Ana iese din autobuz și se oprește la intrarea în școală."),
        ("dan", 2, 4, "Coboară și Dan", "Alege Dan. Păstrează șirul portocaliu pentru urcare. Fă-i un șir albastru pentru coborâre, ca al Anei.",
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
<details><summary>Vezi scena</summary><figure class="scene setup"><img src="{name}.jpg" width="480" height="360" loading="lazy" alt=""><figcaption>{escape(result)}</figcaption></figure></details></li>''')
    trial = '<p>După fiecare pas, apasă săgeata de revenire de sus, apoi steagul verde. Poți compara ce vezi cu poza de la „Vezi scena”.</p>' if key == "atelier" else ""
    return trial + '<ol class="bus-steps">' + ''.join(items) + '</ol>'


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
        hint = f'<details><summary>Indiciu</summary><p>{escape(mission.hint)}</p></details>'
        if a["slug"] == "drive-across-the-city" and key in BUS_STEPS:
            instructions = bus_walkthrough(key, pages)
            hint = ""
        mission_cards.append(f'''<article class="mission" id="{key}">
<h3><span>{label}</span> {escape(mission.title)}</h3><p>{escape(mission.task)}</p>
{hint}{instructions}
<p class="target">{escape(mission.check)}</p>
<details data-model="{key}"><summary>Arată-mi blocurile</summary>{layout}{blocks}
<a href="{key}.sjr" download>Descarcă soluția (.sjr)</a></details></article>''')
    images = ''.join(f'<figure class="scene"><img src="scena-{p}.jpg" width="480" height="360" alt="Scena de pornire pentru {escape(a["title"])}{f", pagina {p}" if len(a["pages"]) > 1 else ""}">'+
                     (f'<figcaption>Pagina {p}</figcaption>' if len(a["pages"]) > 1 else '')+'</figure>' for p in range(1,len(a["pages"])+1))
    steps = ''.join(f'<li>{escape(step)}</li>' for step in a["steps"])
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
<p class="jump">{jump} · <a href="#rezerva-1">Dacă mai ai timp</a></p>

<div class="work"><div><h2>Pregătește scena</h2><p>{a["setup"]}</p>{controls}<h2>Pune blocurile</h2><ol class="steps">{steps}</ol></div><div>{images}</div></div>
<div class="check"><p>{a["check"]}</p></div>
<details class="help"><summary>Arată-mi blocurile</summary>{examples}
<a href="solutie.sjr" download>Descarcă exemplul (.sjr)</a></details>
<section class="challenge"><h2>Prima provocare</h2><p>{a["puzzle"]}</p><details><summary>Un indiciu și soluția</summary><p>{a["answer"]}</p></details></section>
<section class="workshop">
{"".join(mission_cards[:2])}<h2>Dacă mai ai timp</h2>{"".join(mission_cards[2:])}</section>
<details class="help schedule"><summary>Pentru profesor · Planul orei</summary>
<p><b>0–20 min.</b> Arată primul bloc. Copiii așază personajele și încearcă programul. <b>20–28 min.</b> Citiți prima provocare și încercați o soluție.
<b>28–40 min.</b> {missions[0][2].title}. <b>40–55 min.</b> {missions[1][2].title}.
<b>55–60 min.</b> Un copil prezintă proiectul. Salvați.</p></details>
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
<details class="help schedule"><summary>Pentru profesor · Autobuzul școlar (60 min)</summary>
<p>Proiectează fișa. Copiii lucrează în ScratchJr pe tablete.</p>
<ul><li><b>0–10 min.</b> Așezați autobuzul galben, copiii și școala pe grilă.</li>
<li><b>10–20 min.</b> Porniți autobuzul și verificați dacă oprește în stație.</li>
<li><b>20–28 min.</b> Împărțiți drumul până la stație în două mișcări.</li>
<li><b>28–40 min.</b> Programați urcarea Anei și a lui Dan.</li>
<li><b>40–55 min.</b> Duceți copiii la școală și programați coborârea. Rezervele adaugă drumul înapoi și soneria.</li>
<li><b>55–60 min.</b> Apăsați căsuța pentru salvare, regăsiți proiectul după miniatură și reporniți-l.</li></ul>
<p>Dacă un bloc rămâne singur, apropie-l de capătul celuilalt până se îmbină. Dacă se mișcă alt personaj, atinge miniatura celui dorit în stânga. După o probă, săgeata de resetare de sus readuce personajele la locurile de plecare.</p></details>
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
                       path=folder(i)+'/solutie.sjr', pages=a["pages"]))
        missions = list(build_sequence(a["pages"], catalog[a["slug"]]))
        for key, label, mission, pages in missions:
            sj.export(dict(name=f'Tutorial {i+1} - {mission.title}', short=label, thumbnail_title=f'TUTORIAL {i+1}',
                           path=f'{folder(i)}/{key}.sjr', pages=pages))
        (dest / "index.html").write_text(render_activity(i,a,missions),encoding="utf-8")
    (OUT / "index.html").write_text(render_menu(),encoding="utf-8")
