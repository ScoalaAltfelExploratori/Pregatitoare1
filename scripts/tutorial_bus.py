"""Two imports and cumulative classroom steps for the bus tutorial."""
from copy import deepcopy
from html import escape
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from gallery_sizes import size_list
from tutorial_rides import answers


def make_continuation(folder):
    # Keep the first ride intact in its own project. Add Dan, with no blocks,
    # to a copy of the complete Ana program.
    def project(name):
        with ZipFile(folder / name) as archive:
            return json.loads(archive.read("project/data.json"))

    starter = project("import/Autobuz.sjr")
    ride = project("ana.sjr")
    blank = deepcopy(ride["json"])
    for key in blank["page1"]["sprites"]:
        blank["page1"][key]["scripts"] = []
    assert blank == starter["json"]
    ride["name"] = "Ana si Dan"
    scene = ride["json"]["page1"]
    scene["p1_dan"] = project("puzzle.sjr")["json"]["page1"]["p1_dan"]
    scene["p1_dan"]["scripts"] = []
    for order in ["sprites", "layers"]:
        scene[order].append("p1_dan")
    thumb = folder / "import/dan.png"
    # The first capture run needs a project before it can photograph its stage.
    image = (thumb if thumb.exists() else folder / "import/scena.png").read_bytes()
    name = hashlib.md5(image).hexdigest()+".png"
    ride["thumbnail"]["md5"] = name
    with ZipFile(folder / "import/Dan.sjr", "w") as archive:
        for path, data in [("project/data.json", json.dumps(ride,ensure_ascii=False).encode()),
                           ("project/thumbnails/"+name, image)]:
            archive.writestr(ZipInfo(path, (2026,12,17,0,0,0)),data,compress_type=ZIP_DEFLATED)


# Each step changes just one program. The capture runner replays these edits.
STEPS = {
    "solutie": [
        ("autobuz",1,2,"Oprește la stație","Alege autobuzul. Unește steagul cu săgeata spre dreapta. Apasă cifra de sub săgeată și scrie 6.", "Ușa ajunge în dreptul Anei."),
    ],
    "atelier": [
        ("autobuz",1,3,"Dă semnalul","Adaugă plicul închis după săgeată. Apasă triunghiul de sub plic și alege portocaliu.", "Autobuzul a oprit. Ana încă așteaptă."),
        ("ana",1,2,"Ana se apropie","Apasă pe Ana în lista din stânga. Începe cu plicul deschis portocaliu. Leagă de el săgeata în jos.", "Ana face un pas spre autobuz."),
        ("ana",1,3,"Ana urcă","Pune Ascunde după săgeată. Acum încearcă toată cursa de la început.", "Ana dispare abia când autobuzul oprește."),
    ],
    "ana": [
        ("autobuz",1,4,"Pornește spre școală","După plicul portocaliu, adaugă încă o săgeată spre dreapta. Scrie 8.", "Autobuzul ajunge la școală. Ana e înăuntru."),
        ("autobuz",1,5,"Anunță sosirea","La capăt, pune un plic închis albastru. Ce personaj trebuie să-l primească?", "Autobuzul trimite semnalul. Ana încă nu are plicul albastru."),
        ("ana",2,3,"Ana apare la ușă","Păstrează primul șir. Sub el, începe cu plicul deschis albastru. Cât timp Ana e ascunsă, mut-o 8 pași spre dreapta. Apoi arat-o.", "Ana apare la școală, lângă autobuz."),
        ("ana",2,4,"Urcă pe trotuar","După Arată, adaugă un pas în sus.", "Ana a ajuns în dreapta școlii."),
    ],
    "puzzle": [
        ("dan",1,3,"Urcă și Dan","Apasă pe Dan. Dă-i același plic de urcare ca Anei. Adaugă un pas în jos și Ascunde.", "Urcă amândoi. Deocamdată, doar Ana coboară."),
        ("autobuz",1,7,"Împarte drumul","Desprinde plicul albastru. Schimbă 8 în 4. Adaugă plicul închis roșu, încă 4 pași și plicul albastru.", "Ana merge tot 8 pași. Cine va coborî la semnalul roșu?"),
        ("dan",2,3,"Dan coboară primul","La Dan, pornește un al doilea șir cu plicul deschis roșu. Câți pași a mers până aici? Mută-l cât e ascuns, apoi arată-l.", "Dan apare în stânga școlii. Autobuzul o duce pe Ana mai departe."),
        ("dan",2,4,"Dan urcă pe trotuar","Adaugă Sus 1 după Arată. Lasă cele două șiruri ale Anei așa cum sunt.", "Dan și Ana se văd de o parte și de alta a școlii."),
    ],
}


def render_bus(activity, missions, caption, frame, previous, following, source, license_url):
    folder = Path(__file__).resolve().parents[1] / "scratchjr/Tutorials/01-drive-across-the-city"
    stages = {"solutie":activity["pages"], **{key:pages for key,_,_,pages in missions}}
    tasks = {key:mission for key,_,mission,_ in missions}

    images = {}

    def strip(stage, actor, number, length=None):
        sprite = next(s for s in stages[stage][0]["sprites"] if s["id"] == actor)
        code = sprite["scripts"][number-1]
        blocks = [code["trigger"], *code["actions"]][:length]
        text = escape(" → ".join(caption(b) for b in blocks))
        src = images.setdefault((actor, number, text), f"blocuri/{stage}-{actor}-{number}-{len(blocks)}.png")
        return f'<figure class="strip code" data-stage="{stage}" data-actor="p1_{actor}" data-strip="{number}" data-count="{len(blocks)}"><img src="{src}" alt=""><figcaption>{text}</figcaption></figure>'

    def steps(stage):
        items = []
        for i,(actor,n,count,title,action,result) in enumerate(STEPS[stage],1):
            src = f"capturi/{stage}-{i}.jpg"
            who = {"autobuz":"Autobuzul", "ana":"Ana", "dan":"Dan"}[actor]
            items.append(f"""<li class="ride-step"><div><h3>{i}. {title}</h3>
<p>{action}</p><b>{who} · șirul {n}</b>{strip(stage,actor,n,count)}</div>
<figure><a href="{src}"><img src="{src}" alt="{result}"></a><figcaption>{result}</figcaption></figure></li>""")
        return '<ol class="ride-steps">' + ''.join(items) + '</ol>'

    def solution(stage, actors):
        groups = []
        for sprite in stages[stage][0]["sprites"]:
            if sprite["id"] not in actors:
                continue
            codes = ''.join(strip(stage, sprite["id"], n+1) for n in range(len(sprite["scripts"])))
            groups.append(f'<div class="program"><h3>{sprite["name"]}</h3>{codes}</div>')
        return '<div class="programs">'+''.join(groups)+'</div>'

    def grid(stage, sprites):
        return size_list(sprites, resize=False, grid=(stage,1))

    def reserve(key):
        mission = tasks[key]
        code = strip(key,"autobuz",1) if key == "rezerva-1" else (
            '<div class="programs">'+''.join(f'<div><h3>{name}</h3>{strip(key,actor,n)}</div>' for actor,name,n in
                [("scoala","Școala",1),("ana","Ana · șir nou",3),("dan","Dan · șir nou",3)])+'</div>')
        return f"""<section id="{key}" class="extra"><h2>Rezerva {key[-1]} · {mission.title}</h2>
<p>{mission.task} {mission.check}</p>{code}
<figure><img src="capturi/{key}.jpg" alt="{mission.title}"></figure></section>"""

    # The short link already used in class and the full lesson share the Android screenshots.
    pilot = (folder/"import/index.html").read_text(encoding="utf-8")
    guide = pilot[pilot.index('<section class="start"'):pilot.index('<section class="trial">')].rstrip()
    guide = guide.replace('src="','src="import/').replace('href="','href="import/')
    body = f"""<div class="bus-course">
<div class="kicker">Tutorial 1 din 9</div><h1>{activity["title"]}</h1>
<p class="lead">Azi o duci pe Ana la școală. La a doua cursă vine și Dan.</p>
<nav class="jump"><a href="#start">Stația</a> · <a href="#atelier">Urcarea</a> · <a href="#ana">Coborârea</a> · <a href="#dan">Dan</a> · <a href="#puzzle">Puzzle</a> · <a href="#rezerva-1">Rezerve</a> · <a href="#solutii">Soluții</a> · <a href="Fisa_tutorial_01.pdf">Fișa PDF</a></nav>
{guide}
<section class="chapter work grid-setup" id="start">
<h2>Prima cursă · La stație</h2>
<p>În <b>Autobuz-start</b>, toate sunt la locul lor. Dacă ai mutat ceva, verifică grila. Coloana se citește jos, rândul în stânga.</p>
{grid("solutie",stages["solutie"][0]["sprites"])}
<p class="tip">După fiecare pas, apasă săgeata de revenire, apoi steagul verde.</p>
{steps("solutie")}</section>
<section class="chapter" id="atelier"><h2>Ana urcă</h2>
<p>Plicul închis trimite mesajul. Cel deschis îl primește. Potrivește culorile.</p>
{steps("atelier")}</section>
<section class="chapter" id="ana"><h2>Ana coboară</h2>
{steps("ana")}</section>
<article class="chapter" id="dan"><h2>Verifică prima cursă</h2>
{solution("ana",["autobuz","ana"])}
<h2>A doua cursă · Vine și Dan</h2>
<p>Apasă căsuța ca să salvezi prima cursă.</p>
<div class="continuation"><div><h3>Scanează codul QR pentru scena cu Ana și Dan</h3>
<p>Ai fișa pe tabletă? Apasă direct pe cod.</p></div>
<a class="qr" href="import/Dan.sjr" download><img src="import/qr-dan.png" alt="Descarcă scena cu Ana și Dan în stație"></a></div>
<p>În ScratchJr, apasă fundița și alege <b>Dan.sjr</b> din <b>Descărcări</b>. Ana și autobuzul au deja blocuri. Tu îl programezi pe Dan.</p>
<div class="dan-grid"><div>În galerie, apasă pe <b>Ana si Dan</b>.
<a href="import/galerie-dan.png" class="screen gift"><img src="import/galerie-dan.png" alt="Proiectul cu Ana și Dan în galerie"></a></div>
{grid("puzzle",[tasks["puzzle"].actors[0][1]])}</div></article>
<section class="chapter" id="puzzle"><h2>Puzzle greu · Două opriri la școală</h2>
<p>Dan coboară în stânga școlii, Ana în dreapta. Cum împarți cei 8 pași în două drumuri egale?</p>
{steps("puzzle")}</section>
<section class="chapter"><h2>Verifică a doua cursă</h2>
<p>Portocaliu îi cheamă pe amândoi. La roșu coboară Dan. La albastru coboară Ana.</p>
<div class="stops"><figure><img src="capturi/dan-coboara.jpg" alt="Dan lângă autobuz"><figcaption>După 4 pași · Dan</figcaption></figure>
<figure><img src="capturi/puzzle-4.jpg" alt="Ambii copii lângă școală"><figcaption>După încă 4 pași · Ana</figcaption></figure></div></section>
{reserve("rezerva-1")}{reserve("rezerva-2")}
{answers(folder,"Două opriri la școală",solution("puzzle",["autobuz","ana","dan"]),[
    ("solutie","La stație"),("atelier","Ana urcă"),("ana","Ana coboară"),("puzzle","Două opriri"),
    ("rezerva-1","Înapoi la garaj"),("rezerva-2","Sună de intrare")])}
<nav class="turn" aria-label="Parcurs">{previous}{following}</nav></div>"""
    credit = f'Adaptare după <a href="{source}/{activity["slug"]}">{activity["official"]}</a>, DevTech Research Group, Boston College. <a href="{license_url}">CC BY-SA 4.0</a>.'
    html = frame(activity["title"], "../", body, credit)
    return html.replace("</head>",'<link rel="stylesheet" href="import/import.css"><link rel="stylesheet" href="autobuz.css"><link rel="stylesheet" href="../rides.css"></head>')
