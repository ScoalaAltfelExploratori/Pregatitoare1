"""Rebuild the nine static tutorial pages and their optional ScratchJr solutions."""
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
sj.ASSETS.update(Car=(534,220), Sun=(176,176), Moon=(204,204), Bat=(174,85), Frog=(195,166), Basketball=(96,96), Boat2=(488,425))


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
    dict(slug="drive-across-the-city", title="Cu mașina prin oraș", short="Mașina",
         goal="Condu mașina șase pătrățele până la stație.", skill="Steagul și distanța", official="Drive Across the City",
         setup="Apasă căsuța, apoi + pentru un proiect nou. Atinge peisajul de sus, alege orașul și apasă bifa. Cu + din stânga adaugă mașina. Dacă pisica e în drum, ține apăsat pe ea și atinge crucea.",
         steps=["Trage mașina în stânga străzii. Dacă e prea mare, trage blocul mov Micșorează jos și atinge-l de câteva ori. Pornește grila și numără cu degetul șase pătrățele spre dreapta. Acolo e stația.",
                "Alege mașina din stânga. Din galben trage steagul verde jos, în zona de cod. Din albastru trage săgeata spre dreapta până se lipește de steag.",
                "Atinge cifra de sub săgeată și scrie 6. Apasă steagul verde de sus. Urmărește centrul mașinii până la stație."],
         check="Mașina pleacă la steag și se oprește după șase pătrățele.",
         puzzle="Un pasager așteaptă la jumătatea drumului. Poți opri chiar lângă el schimbând o singură cifră?",
         answer="Șase pași împărțiți în două părți egale dau trei. Pune 3 sub săgeată și pornește din nou.",
         bridge="La cursă vei pune același drum de șase pătrățele la două personaje.",
         pages=[page("City",actor("masina","Car","Mașină",108,264,.26,flag(b("forward",6))))]),
    dict(slug="run-a-race",title="Cine ajunge primul?",short="Cursa",skill="Viteza",official="Run a Race",
         goal="Doi alergători au aceeași linie de sosire. Fă-l pe iepure să ajungă primul.",
         setup="Deschide un proiect nou cu parcul. Adaugă cățelul și iepurele. Pune-i aproape de marginea stângă, unul sub altul, pe aceeași coloană a grilei.",
         steps=["Alege cățelul. Construiește drumul mașinii: steag verde și șase pași la dreapta.",
                "Între steag și săgeată pune blocul portocaliu de viteză. Alege viteza mică. La iepure fă același drum și alege viteza mare.",
                "Arată unde se termină fiecare culoar. Cine trece primul de linie? Apasă steagul o singură dată pentru ambii alergători."],
         check="Iepurele ajunge primul. La final, amândoi sunt din nou pe aceeași coloană.",
         puzzle="La revanșă trebuie să câștige cățelul. Pista are tot șase pătrățele.",
         answer="Schimbă vitezele între ele. Lasă ambele săgeți la 6 și dă din nou startul.",
         bridge="La apus vei mișca un personaj în jos. Mai târziu poți folosi viteza mică pentru un apus lent.",
         pages=[page("Park",actor("caine","Dog","Cățel",84,168,.32,flag(b("setspeed",0),b("forward",6))),
                     actor("iepure","Rabbit","Iepure",84,264,.34,flag(b("setspeed",2),b("forward",6))))]),
    dict(slug="sunset",title="Soarele apune",short="Apusul",skill="Ascunde",official="Sunset",
         goal="Coboară soarele până la orizont și fă-l să dispară.",
         setup="Într-un proiect nou alege plaja de zi și adaugă soarele din biblioteca de personaje. Pune centrul soarelui la două pătrățele deasupra liniei dintre cer și mare.",
         steps=["Selectează soarele. Leagă steagul verde de săgeata în jos și pune 2 sub ea. Pornește ca să vezi unde ajunge.",
                "Din categoria mov lipește Ascunde după săgeată. Atinge steagul din nou și urmărește ultima clipă în care vezi soarele.",
                "Apasă căsuța ca să salvezi proiectul. Vei reveni la această plajă ca să faci să răsară luna."],
         check="Vezi soarele coborând. Dispare abia când și-a terminat drumul.",
         puzzle="Cum faci ca apusul să dureze mai mult și să se termine în același loc?",
         answer="Folosește viteza mică din cursă. Pune blocul imediat după steag și păstrează Jos 2 → Ascunde.",
         bridge="În tutorialul următor adaugi o pagină chiar după dispariția soarelui.",
         pages=[page("BeachDay",sun())]),
    dict(slug="moonrise-after-sunset",title="După soare răsare luna",short="Luna",skill="Pagina următoare",official="Moonrise after Sunset",
         goal="După apus, privim cerul prin telescop. Schimbă scena și fă luna să urce printre stele.",
         setup="Redeschide apusul. Pentru povestea de azi, soarele are un singur șir: Steag → Jos 2 → Ascunde. Dacă ai făcut și răsăritul și vrei să-l păstrezi, pornește un proiect nou cu plaja și acest șir scurt.",
         steps=["Atinge + de sub paginile din dreapta. Pe pagina 2 alege decorul Spațiu, cu planeta cu inele. Pune luna în jumătatea de jos, la dreapta planetei.",
                "Pe pagina 2, pune la lună un steag și patru pași în sus. Apoi atinge miniatura paginii 1 și alege soarele.",
                "După Ascunde, lipește blocul roșu care arată pagina 2. Pornește cu steagul de pe pagina 1 și lasă povestea să curgă."],
         check="Soarele dispare. Decorul se schimbă singur, apoi luna urcă pe noua pagină.",
         puzzle="Vrei să fotografiezi luna la jumătatea urcării. Unde poți opri luna ca să o prinzi în cadru?",
         answer="Pe pagina 2 schimbă Sus 4 în Sus 2. Încearcă toată povestea pornind de pe pagina 1.",
         bridge="Ai dat câte un program soarelui și lunii. În pădure vei da două programe pe aceeași pagină.",
         pages=[page("BeachDay",sun(True)),page("Space",actor("luna","Moon","Lună",300,192,.4,flag(b("up",4))))]),
    dict(slug="spooky-forest",title="Foșnet în pădure",short="Pădurea",skill="Două personaje, două acțiuni",official="Spooky Forest",
         goal="La același semnal, liliacul zboară și broscuța sare să se ascundă.",
         setup="Într-un proiect nou alege pădurea. Pune un liliac sus în stânga și o broscuță jos, aproape de mijloc.",
         steps=["Alege liliacul din lista din stânga. Pune steag verde și patru pași la dreapta.",
                "Acum atinge miniatura broscuței. Pune steag, blocul albastru de săritură cu 2, apoi Ascunde, ca la apus.",
                "Apasă steagul de sus. Un coleg urmărește liliacul, iar altul spune ce a făcut broscuța înainte să se ascundă."],
         check="Liliacul înaintează și rămâne la vedere. Broscuța sare pe loc și apoi dispare.",
         puzzle="Liliacul trebuie să revină în copac atunci când îl atingi. Cum îl aduci la loc după primul zbor?",
         answer="Adaugă la liliac un șir separat: La atingere → Stânga 4. După zbor, atinge liliacul de pe scenă. El face drumul înapoi, iar broscuța stă ascunsă.",
         bridge="Broscuța a făcut o singură săritură. La baschet vei programa o mișcare care se repetă.",
         pages=[page("Woods",actor("liliac","Bat","Liliac",108,96,.48,flag(b("forward",4))),
                     actor("broasca","Frog","Broscuță",264,258,.37,flag(b("hop",2),b("hide"))))]),
    dict(slug="dribble-a-basketball",title="Trei driblinguri",short="Baschet",skill="Repetă de un număr de ori",official="Dribble a Basketball",
         goal="Fă mingea să atingă podeaua de trei ori și prinde-o la înălțimea inițială.",
         setup="Într-un proiect nou alege sala de sport și mingea de baschet. Lasă două pătrățele între minge și punctul unde vrei să atingă podeaua.",
         steps=["La minge leagă Steag → Jos 2 → Sus 2. Probează un singur dribling. Mingea trebuie să revină unde a pornit.",
                "Deschide categoria portocalie. După steag pune blocul Repetă și așază între brațele lui ambele săgeți, în aceeași ordine.",
                "Atinge cifra de la Repetă și alege 3. Pornește și numără de câte ori ajunge mingea jos."],
         check="După exact trei atingeri ale podelei, mingea se oprește sus.",
         puzzle="Antrenorul cere două driblinguri lente. Cum le faci păstrând aceeași înălțime?",
         answer="Între steag și Repetă pune Viteză mică. Schimbă 3 în 2 la Repetă. Ambele săgeți rămân la 2.",
         bridge="Pe scenă vei repeta un pas de dans. De data aceasta, tu vei decide când se încheie muzica.",
         pages=[page("Gym",actor("minge","Basketball","Minge",240,216,.7,flag(repeat(3,b("down",2),b("up",2)))))]),
    dict(slug="dance-party",title="Dans până la semnal",short="Dans",skill="Sunet și repetare continuă",official="Dance Party",
         goal="Inventează un pas care se aude, se vede și se repetă până oprești spectacolul.",
         setup="Într-un proiect nou alege scena de teatru și pune broscuța în mijloc. Folosești sunetul Pop din aplicație.",
         steps=["Construiește la broscuță Steag → Pop → Dreapta 2 → Stânga 2. Pornește și urmărește cum se întoarce în mijlocul scenei.",
                "La capăt lipește blocul roșu cu săgeata circulară, Repetă mereu. Pornește și bate din palme la fiecare Pop.",
                "Lasă să treacă trei ture, apoi atinge butonul roșu Stop de sus."],
         check="Fiecare tură începe cu Pop. Broscuța revine la loc și dansează până apeși Stop.",
         puzzle="Spectacolul are nevoie de un final. Cum faci exact trei ture fără să apeși Stop?",
         answer="Scoate Repetă mereu. După steag pune Repetă 3 din portocaliu. Înăuntru pune Pop → Dreapta 2 → Stânga 2, ca la driblinguri.",
         bridge="În parc vei alege alt semnal: cățelul îi va da iepurelui rândul să răspundă.",
         pages=[page("Theatre",actor("broasca","Frog","Broscuță",216,240,.42,flag(b("playsnd","pop.mp3"),b("forward",2),b("back",2),b("forever"))))]),
    dict(slug="meet-and-greet",title="Ne întâlnim în parc",short="Salutul",skill="Un mesaj între personaje",official="Meet and Greet",
         goal="Cățelul se apropie și salută. Iepurele îi răspunde când îi vine rândul.",
         setup="Într-un proiect nou deschide parcul. Pune cățelul în stânga și iepurele la opt pătrățele în dreapta lui, la aceeași înălțime.",
         steps=["La cățel pune Steag → Dreapta 4. Din mov atașează balonul Spune. Atinge textul și scrie «Salut!».",
                "La sfârșitul aceluiași șir pune plicul închis din galben, Trimite. Alege portocaliu din săgeata de sub el.",
                "La iepure începe cu plicul deschis portocaliu, Primește. Leagă balonul «Bună!». Apasă steagul și urmărește cine vorbește primul."],
         check="Cățelul se apropie și spune «Salut!». Iepurele își arată balonul după salutul cățelului.",
         puzzle="Iepurele recunoaște un prieten. Îl poți face să sară de bucurie înainte să spună «Bună!»?",
         answer="La iepure lasă plicul portocaliu la început și pune Sări 2 între plic și balon. Cățelul păstrează salutul lui.",
         bridge="Păstrează proiectul cu ambele personaje. La dialog, iepurele va putea trimite și el un plic.",
         pages=[greeting()]),
    dict(slug="conversation",title="Vii la joacă?",short="Dialogul",skill="Două culori, trei replici",official="Conversation",
         goal="Fă un dialog în care cățelul întreabă, iepurele răspunde, iar cățelul încheie.",
         setup="Deschide salutul inițial din parc de la tutorialul 8. Dacă ai continuat până la jocul cu mingea, poți păstra acel proiect și deschide un parc nou. Pune cățelul în stânga și iepurele la opt pătrățele în dreapta lui.",
         steps=["Păstrează mersul și plicul portocaliu. În balonul cățelului scrie «Jucăm?». La iepure schimbă replica în «Da!».",
                "După «Da!», iepurele trimite un plic închis albastru. Cățelul are nevoie de un al doilea șir: plic deschis albastru → Spune «Hai!».",
                "Înainte de steag, arătați cu degetul cine începe fiecare replică. Apoi jucați scena și citiți baloanele pe rând."],
         check="Apar trei baloane, o singură dată fiecare. Cățelul are prima și ultima replică.",
         puzzle="Iepurele propune «La minge!». Cum îi dai cuvântul încă o dată după «Hai!»?",
         answer="După «Hai!» cățelul trimite verde. La iepure adaugă un șir separat: Primește verde → Spune «La minge!». Acum se aud în clasă patru replici când le citiți cu voce tare.",
         bridge="În Lecția 1, ștafeta folosește aceeași idee: un mesaj îi spune următorului alergător când îi vine rândul.",
         pages=[greeting(True)]),
]

SOURCE = "https://www.scratchjr.org/teach/activities"
LICENSE = "https://creativecommons.org/licenses/by-sa/4.0/"
LABELS = {"onflag":"Steag verde", "down":"Jos", "up":"Sus", "forward":"Dreapta", "back":"Stânga",
          "hide":"Ascunde", "hop":"Sări", "playsnd":"Pop", "forever":"Repetă mereu", "gotopage":"Mergi la pagina",
          "onmessage":"Primește", "message":"Trimite", "say":"Spune", "setspeed":"Viteză"}
LABELS.update(onclick="La atingere", wait="Așteaptă", show="Arată")
VALUES = {"Orange":"portocaliu", "Blue":"albastru", "Green":"verde"}


def caption(cmd):
    if "repeat" in cmd:
        body = " → ".join(caption(c) for c in cmd["body"])
        return f'Repetă {cmd["repeat"]} ori ({body})'
    kind, value = cmd["block"], cmd["value"]
    if kind == "setspeed":
        value = ["mică","medie","mare"][value]
    if kind == "say":
        value = f"«{value}»"
    if value in ("null","pop.mp3"):
        return LABELS[kind]
    return f"{LABELS[kind]} {VALUES.get(value, value)}"


def frame(title, prefix, body, footer):
    return f'''<!doctype html>
<html lang="ro"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} · Tutoriale ScratchJr</title><link rel="stylesheet" href="{prefix}tutorials.css"></head>
<body><a class="skip" href="#continut">Sari la conținut</a>
<header class="bar"><nav aria-label="Navigare"><a href="{prefix}../../index.html">Școala altfel</a><a href="{prefix}../index.html">Curs ScratchJr</a><a href="{prefix}index.html">Tutoriale</a></nav></header>
<main id="continut">{body}</main><footer>{footer}</footer></body></html>
'''


def folder(i):
    return f'{i+1:02d}-{activities[i]["slug"]}'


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
            examples.append(f'<section class="actor"><h3>{sprite["name"]}{page_number}</h3>{"".join(strips)}</section>')
    return "".join(examples)


def render_activity(i, a, missions):
    saved_images = {}
    examples = program_figures(a["pages"], saved_images)
    mission_cards = []
    for key, label, mission, pages in missions:
        blocks = program_figures(pages, saved_images, key+"-")
        new_scenes = {number for number, _ in mission.actors}
        new_scenes.update(range(len(pages)-len(mission.pages)+1, len(pages)+1))
        layout = "".join(f'<figure class="scene setup"><img loading="lazy" data-page="{number}" src="{key}-scena-{number}.jpg" width="480" height="360" alt="Pozițiile de pornire pentru {escape(mission.title)}, pagina {number}"><figcaption>Așezarea personajelor · pagina {number}</figcaption></figure>' for number in sorted(new_scenes))
        mission_cards.append(f'''<article class="mission" id="{key}">
<h3><span>{label}</span> {escape(mission.title)}</h3><p>{escape(mission.task)}</p>
<details><summary>Indiciu</summary><p>{escape(mission.hint)}</p></details>
<p class="target"><strong>La probă.</strong> {escape(mission.check)}</p>
<details data-model="{key}"><summary>Vezi blocurile și proiectul</summary>{layout}{blocks}
<a href="{key}.sjr" download>Descarcă soluția · {escape(mission.title)} (.sjr)</a></details></article>''')
    images = ''.join(f'<figure class="scene"><img src="scena-{p}.jpg" width="480" height="360" alt="Scena de pornire pentru {escape(a["title"])}{f", pagina {p}" if len(a["pages"]) > 1 else ""}">'+
                     (f'<figcaption>Pagina {p}</figcaption>' if len(a["pages"]) > 1 else '')+'</figure>' for p in range(1,len(a["pages"])+1))
    steps = ''.join(f'<li>{escape(step)}</li>' for step in a["steps"])
    controls = ''
    if i == 0:
        buttons = [('setbkg','Alege decorul'),('personaj','Adaugă personaj'),('grid','Arată grila'),('go','Pornește')]
        controls = '<ul class="controls" aria-label="Butoane în editor">' + ''.join(
            f'<li><img src="buton-{key}.png" alt="">{label}</li>' for key,label in buttons) + '</ul>'
    previous = f'<a href="../{folder(i-1)}/index.html">← {activities[i-1]["title"]}</a>' if i else '<a href="../index.html">← Toate tutorialele</a>'
    following = f'<a href="../{folder(i+1)}/index.html">{activities[i+1]["title"]} →</a>' if i+1<len(activities) else '<a href="../../../materiale/Lectia_01_ScratchJr/index.html">Lecția 1 · Cursa cu ștafetă →</a>'
    body = f'''
<div class="kicker">Tutorial {i+1} din 9</div><h1>{a["title"]}</h1><p class="lead">{a["goal"]}</p>
<p class="jump"><a href="#atelier">Mergi la atelier și puzzle</a> · <a href="#rezerva-1">Cele două rezerve</a></p>
<details class="help schedule"><summary>Pentru profesor · Cum împărțim ora</summary>
<p><b>0–20 min.</b> Pregătiți scena și construiți exemplul de bază. <b>20–28 min.</b> Încercați prima provocare.
<b>28–40 min.</b> Lucrați la „{missions[0][2].title}”. <b>40–55 min.</b> Rezolvați „{missions[1][2].title}”.
<b>55–60 min.</b> Un copil arată blocul decisiv. Salvați și regăsiți proiectul în galerie. Rezervele sunt pentru cei care termină mai repede sau pentru întâlnirea următoare.</p></details>
<div class="work"><div><h2>Pregătește scena</h2><p>{a["setup"]}</p>{controls}<h2>Construiește și încearcă</h2><ol class="steps">{steps}</ol></div><div>{images}</div></div>
<div class="check"><strong>Ce ar trebui să vezi</strong><p>{a["check"]}</p></div>
<details class="help"><summary>Arată blocurile, personaj cu personaj</summary>{examples}
<a href="solutie.sjr" download>Descarcă exemplul pentru ScratchJr (.sjr)</a></details>
<section class="challenge"><h2>Prima provocare</h2><p>{a["puzzle"]}</p><details><summary>Un indiciu și soluția</summary><p>{a["answer"]}</p></details></section>
<section class="workshop"><h2>Continuă pe aceeași tabletă</h2><p>Lucrează în același proiect. După fiecare misiune, fă proba înainte să adaugi următoarele blocuri.</p>
{"".join(mission_cards[:2])}<h2>Dacă mai ai timp</h2><p>Continuă din puzzle-ul greu. Joacă cele două rezerve în ordine.</p>{"".join(mission_cards[2:])}</section>
<p>{a["bridge"]}</p><nav class="turn" aria-label="Parcurs">{previous}{following}</nav>'''
    credit = f'Adaptare în română după <a href="{SOURCE}/{a["slug"]}">{escape(a["official"])}</a>, DevTech Research Group, Boston College. Atelierul, puzzle-ul și rezervele au fost create pentru acest curs. <a href="{LICENSE}">CC BY-SA 4.0</a>.'
    return frame(a["title"], "../", body, credit)


def render_menu():
    cards = ''.join(f'''<li><a class="card" href="{folder(i)}/index.html"><img loading="lazy" src="{folder(i)}/scena-1.jpg" width="480" height="360" alt=""><div><span class="kicker">Tutorial {i+1}</span><h2>{a["title"]}</h2><p>{a["skill"]}</p></div></a></li>''' for i,a in enumerate(activities))
    body = f'''
<div class="kicker">Primii pași pe tabletă</div><h1>Tutoriale ScratchJr</h1>
<p class="lead">Lucrează o oră în același proiect. După primele blocuri și prima provocare, fiecare tutorial are un atelier, un puzzle greu și două misiuni de rezervă. Toate folosesc personaje și decoruri din ScratchJr.</p>
<a class="start" href="{folder(0)}/index.html">Începe cu mașina →</a>
<details class="help schedule"><summary>Pentru profesor · Prima oră pe tablete (60 min)</summary>
<p>Ținta primei ore este ca fiecare copil să poată alege un personaj, lipi două blocuri, schimba o cifră și regăsi proiectul în galerie. Proiectează fișa. Copiii țin ScratchJr deschis pe tabletă.</p>
<ul><li><b>0–10 min.</b> Arată căsuța, proiectul nou și bifa. Fiecare copil deschide orașul și adaugă mașina.</li>
<li><b>10–20 min.</b> Construiește pe proiector un bloc pe rând. Copiii pornesc mașina și arată unde s-a oprit.</li>
<li><b>20–28 min.</b> Opriți la jumătate. Un copil prezice distanța, altul arată cifra care trebuie schimbată.</li>
<li><b>28–40 min.</b> Construiți două stații cu o pauză pentru pasager.</li>
<li><b>40–55 min.</b> Aduceți mașina în garaj. Copiii care termină mai repede pot adăuga o cursă la atingere, apoi linia expres.</li>
<li><b>55–60 min.</b> Apăsați căsuța pentru salvare, regăsiți proiectul după miniatură și reporniți-l.</li></ul>
<p>Dacă un bloc rămâne singur, apropie-l de capătul celuilalt până se îmbină. Dacă se mișcă alt personaj, atinge miniatura celui dorit în stânga. După o probă, săgeata de resetare de sus readuce personajele la locurile de plecare.</p></details>
<ol class="cards">{cards}</ol><p>După dialog, continuă cu <a href="../../materiale/Lectia_01_ScratchJr/index.html">Lecția 1 · Cursa cu ștafetă</a>.</p>'''
    return frame("Primii pași pe tabletă", "", body, f'După cele nouă <a href="{SOURCE}">activități oficiale ScratchJr</a> ale DevTech Research Group, Boston College. Adaptări în română și provocări pentru clasă, <a href="{LICENSE}">CC BY-SA 4.0</a>.')


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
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
