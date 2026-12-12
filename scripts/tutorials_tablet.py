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
         goal="Ana și Dan așteaptă pe trotuar. Tu conduci autobuzul școlar. Unde oprești ca să-i iei?",
         skill="Oprirea în stație și urcarea copiilor", official="Drive Across the City",
         setup="Apasă căsuța, apoi +. Alege cartierul de la butonul cu peisaj. Din + de sub personaje adaugă autobuzul galben, o fată, un băiat și școala. Ca să scoți pisica, ține degetul pe ea și atinge crucea.",
         steps=["Numără patru pătrățele spre dreapta de la mijlocul autobuzului. Acolo e stația, între Ana și Dan.",
                "Atinge poza autobuzului. Folosește aceleași două blocuri ca la taxi: steagul verde și săgeata spre dreapta. De data asta, scrie 4 sub săgeată.",
                "Apasă steagul verde de sus. Unde s-a oprit autobuzul?"],
         check="Ana și Dan ar trebui să fie chiar lângă autobuz.",
         puzzle="Șoferul vede de departe stația. Fă-l să meargă întâi două pătrățele și apoi să ajungă lângă copii. Cât mai are de mers?",
         answer="Mai are două pătrățele. Încearcă Dreapta 2 și încă un Dreapta 2. Apoi pune la loc Dreapta 4, ca în pozele pentru urcare.",
         pages=[dict(background="Suburbs.svg", focus="autobuz", sprites=[
             actor("scoala","School","Școala",348,150,.35),
             actor("autobuz","Bus","Autobuzul",108,240,.20,flag(b("forward",4))),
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
         pages=[page("Park",actor("caine","Dog","Cățel",84,168,.30,flag(b("setspeed",0),b("forward",6))),
                     actor("iepure","Rabbit","Iepure",84,264,.35,flag(b("setspeed",2),b("forward",6))))]),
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
         pages=[page("Woods",actor("liliac","Bat","Liliac",108,96,.50,flag(b("forward",4))),
                     actor("broasca","Frog","Broscuță",264,258,.35,flag(b("hop",2),b("hide"))))]),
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
         pages=[page("Theatre",actor("broasca","Frog","Broscuță",216,240,.40,flag(b("playsnd","pop.mp3"),b("forward",2),b("back",2),b("forever"))))]),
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


def taxi_grid(file, description, caption):
    return f'''<figure class="scene setup"><a href="{file}" aria-label="Mărește captura: {description}"><img src="{file}" width="1240" height="946" alt="{description}"></a><figcaption>{caption}</figcaption></figure>'''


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
         "La taxi, începe un șir nou cu degetul galben: Dreapta 8, apoi Trimite albastru. La Mara, începe cu plicul deschis albastru. Pune Dreapta 8 cât e ascunsă, apoi Arată și Sus 3.",
         "Apasă steagul. Când taxiul oprește la copac, atinge-o pe Mara ca să urce. Atinge apoi taxiul. Unde o vezi coborând?",
         winter([pickup, script("onclick", to_cabin, send("Blue"))], [tap_board, mara_exit])),
        ("atelier", "3. O singură pornire",
         "Fă toată cursa de la steag. La taxi, după primele cinci pătrățele trimite portocaliu. Mută aici și drumul la cabană cu plicul albastru. La Mara, înlocuiește degetul galben de la urcare cu plicul deschis portocaliu.",
         "Ține mâinile departe de scenă după ce apeși steagul. Mara așteaptă la copac, urcă și reapare la ușa cabanei?",
         winter([flag(*outward)], mara_auto)),
        ("retur", "4. Taxiul se întoarce gol",
         "Mara rămâne la cabană. La capătul șirului taxiului pune ceasul portocaliu pe 10, pentru o secundă. Pune două săgeți spre stânga: una până la copac și alta până la locul de plecare.",
         "Sunt opt pătrățele de la cabană la copac. Câte mai sunt de la copac la plecare? Verifică dacă Mara rămâne la cabană când pleacă taxiul.",
         winter([flag(*outward, b("wait", 10), back_to_tree, back_to_start)], mara_auto)),
        ("puzzle", "5. Puzzle greu · Schimb de pasageri",
         "Fratele Marei, Luca, iese din cabană. El vrea să meargă la copac. Abia acum adaugă băiatul. Pune-l în dreapta ușii cabanei, la două rânduri deasupra drumului. Mara pornește tot de la copac. După ce coboară Mara, taxiul îl ia pe Luca, îl lasă la copac și se întoarce gol la plecare.",
         "La cabană trimite galben pentru urcarea lui Luca. Între cele două săgeți spre stânga trimite verde: acolo vrea să coboare. La final, poți arăta unde a rămas fiecare copil?",
         winter([flag(*outward, send("Yellow"), *bring_luca)], mara_auto,
                [receive("Yellow", *board), luca_exit])),
        ("rezerva-1", "Rezerva 1 · Luca pleacă la comandă",
         "Luca încă își pune mănușile. Oprește cursa de la steag după coborârea Marei. Când îl atingi pe Luca la cabană, el urcă, se așază (Așteaptă 5) și trimite galben. La taxi mută drumul de întoarcere într-un șir care începe cu plicul deschis galben.",
         "Lasă taxiul să aștepte. Atinge-l pe Luca. El coboară la copac, iar Mara rămâne la cabană.",
         winter([flag(*outward), receive("Yellow", *bring_luca)], mara_auto, calls)),
        ("rezerva-2", "Rezerva 2 · Semnalul de la cabană",
         "Luca așteaptă două semnale ca să știe că a sosit taxiul lui. După plicul albastru, pune sunetul Pop și o pauză scurtă în blocul Repetă. Alege numărul de repetări.",
         "Ascultă semnalul până la capăt, apoi atinge-l pe Luca. Cine se întoarce la copac? Cine rămâne la cabană?",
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
            caption = "Mara a coborât la cabană." if key == "jumatate" else "Mara e la cabană, Luca e la copac, iar taxiul e gol."
            photo = f'<figure class="scene setup"><img loading="lazy" src="{key}-sosire.jpg" width="480" height="360" alt="" data-result><figcaption>{caption}</figcaption></figure>'
        grid = ""
        if key == "puzzle":
            grid = size_list(scene["sprites"][-1:]) + taxi_grid("grila-luca.png", "Luca lângă cabană, la coloana 17 și rândul 9",
                            "Pune-l pe Luca la coloana 17, rândul 9. Mara rămâne la coloana 7, pe același rând.")
            examples = '<figure class="scene setup"><img loading="lazy" src="puzzle-statii.jpg" data-page="1" width="480" height="360" alt="Mara la copac și Luca în dreapta cabanei, înainte de pornire"><figcaption>Aici îi așezi înainte de prima cursă cu doi pasageri.</figcaption></figure>' + examples
        cards.append(f'''<article class="mission" id="{key}"><h3>{escape(title)}</h3><p>{escape(action)}</p>{grid}<p class="target">{escape(check)}</p>
{photo}<details data-model="{key}"><summary>Arată-mi blocurile</summary>{examples}<a href="{key}.sjr" download>Descarcă exemplul (.sjr)</a></details></article>''')
    body = f'''
<div class="kicker">Lecția 0 · Pe tabletă · 60 de minute</div><h1>{TAXI_TITLE}</h1>
<p class="lead">Mara așteaptă lângă copac. Îi este frig și vrea să ajungă la cabană. Tu conduci taxiul roșu. În primele patru exerciții o duci doar pe Mara.</p>
<p class="jump"><a href="Fisa_tutorial_00.pdf">Fișa pentru tabletă · PDF</a></p>
<div class="work"><div><h2>Pregătește stația</h2><ol class="steps">
<li>Apasă căsuța, apoi <b>+</b>. Alege decorul de iarnă cu cabana. Din galeria de personaje adaugă mașina roșie și o fată. Ea este Mara.</li>
<li>{HOW_TO_SIZE}</li>
<li>{GRID_GUIDE}{size_list(first["sprites"])}</li>
</ol></div>{taxi_grid("grila-pornire.png", "Pozițiile de plecare ale taxiului și ale Marei pe grilă", "Taxi: coloana 3, rândul 7. Mara: coloana 7, rândul 9. Atinge poza ca s-o mărești.")}</div>
<div class="work"><div><h2>1. Ia-o pe Mara de la copac</h2><ol class="steps">
<li>Alege taxiul. Leagă steagul verde de săgeata spre dreapta și scrie <b>5</b>.</li>
<li>Alege-o pe Mara. Leagă degetul galben de <b>Jos 2</b>, apoi de blocul mov <b>Ascunde</b>.</li>
<li>Apasă steagul. Așteaptă să oprească taxiul, apoi atinge-o pe Mara pe scenă. O vezi cum ajunge la portieră și dispare în mașină?</li>
</ol></div><figure class="scene"><img src="scena-1.jpg" width="480" height="360" alt="Mara așteaptă lângă copac, între taxiul roșu și cabană."></figure></div>
<figure class="scene setup"><img loading="lazy" src="mara-in-taxi.jpg" width="480" height="360" alt=""><figcaption>Mara a urcat. La pasul următor o duci la cabană.</figcaption></figure>
<details class="help"><summary>Arată-mi blocurile</summary>{program_figures(pages, {})}
<a href="solutie.sjr" download>Descarcă exemplul (.sjr)</a></details>
<section class="workshop"><h2>Cursa Marei</h2>
<p>Păstrează blocurile de la cursa dinainte. Înainte de fiecare probă, apasă săgeata de revenire de sus ca să readuci taxiul și pasagerii la locurile de plecare.</p>
{''.join(cards[:3])}
<h2>Al doilea pasager</h2>{cards[3]}
<h2>Dacă mai ai timp</h2>{''.join(cards[4:])}</section>
<p>Apasă căsuța ca să salvezi cursa. La autobuz vei folosi aceleași două blocuri ca să oprești în stație.</p>
<details class="help schedule" id="plan"><summary>Pentru profesor · Planul orei</summary>
<p>Toate resursele sunt în galeria ScratchJr: decorul de iarnă cu cabana, mașina roșie cu șofer, fata cu fustă mov, băiatul cu bluză galbenă și sunetul Pop. Băiatul intră în proiect la exercițiul 5.</p>
<ul><li><b>0–8 min.</b> Așezați taxiul și fata pe grilă. Un copil arată stația, altul arată destinația.</li>
<li><b>8–16 min.</b> Programați oprirea la copac. Atingeți fata doar după sosirea taxiului și urmăriți urcarea.</li>
<li><b>16–26 min.</b> Construiți cursa la atingere și șirul albastru al Marei. Verificați locul unde reapare fata.</li>
<li><b>26–36 min.</b> Înlocuiți atingerea cu plicul portocaliu. Încercați o cursă completă de la steag.</li>
<li><b>36–43 min.</b> Calculați returul gol. Fata trebuie să rămână la destinație.</li>
<li><b>43–55 min.</b> După ce fiecare copil a dus-o pe Mara și a întors taxiul gol, adăugați băiatul la cabană. Construiți schimbul de pasageri. Folosiți rezervele cu cei care termină mai repede.</li>
<li><b>55–60 min.</b> Un copil urmărește taxiul, altul povestește unde coboară fiecare pasager. Salvați și regăsiți proiectul în galerie.</li></ul></details>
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
        hint = f'<details><summary>Indiciu</summary><p>{escape(mission.hint)}</p></details>'
        if a["slug"] == "drive-across-the-city" and key in BUS_STEPS:
            instructions = bus_walkthrough(key, pages)
            hint = ""
        mission_cards.append(f'''<article class="mission" id="{key}">
<h3><span>{label}</span> {escape(mission.title)}</h3><p>{escape(mission.task)}</p>
{added}{hint}{instructions}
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
<p class="jump">{jump} · <a href="#rezerva-1">Dacă mai ai timp</a> · <a href="Fisa_tutorial_{i+1:02}.pdf">Fișa pentru tabletă · PDF</a></p>

<div class="work"><div><h2>Pregătește scena</h2><p>{a["setup"]}</p>{controls}<p>{HOW_TO_SIZE}</p><p>{GRID_GUIDE}</p>{''.join(scene_sizes(number, scene["sprites"], len(a["pages"])) for number, scene in enumerate(a["pages"], 1))}<h2>Pune blocurile</h2><ol class="steps">{steps}</ol></div><div>{images}</div></div>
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
                       path=folder(i)+'/solutie.sjr', pages=a["pages"]), gallery_defaults=True)
        missions = list(build_sequence(a["pages"], catalog[a["slug"]]))
        for key, label, mission, pages in missions:
            sj.export(dict(name=f'Tutorial {i+1} - {mission.title}', short=label, thumbnail_title=f'TUTORIAL {i+1}',
                           path=f'{folder(i)}/{key}.sjr', pages=pages), gallery_defaults=True)
        (dest / "index.html").write_text(render_activity(i,a,missions),encoding="utf-8")
    (OUT / "index.html").write_text(render_menu(),encoding="utf-8")
