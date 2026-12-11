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
         goal="Astăzi conduci tu. Arată-mi unde vrei să oprească mașina după șase pătrățele.", skill="Steagul și distanța", official="Drive Across the City",
         setup="Apasă pe căsuță, apoi pe +. Atinge desenul cu peisaj de sus, alege orașul și apasă bifa. Cu + din stânga adaugi mașina. Ca să scoți pisica, ține degetul pe ea și atinge crucea.",
         steps=["Așază mașina în stânga străzii. Dacă ocupă prea mult loc, trage jos blocul mov Micșorează și atinge-l de câteva ori. Pornește grila. De la mijlocul mașinii, numără șase pătrățele spre dreapta.",
                "Atinge poza mașinii din stânga. Trage jos steagul din grupa galbenă. Din grupa albastră ia săgeata spre dreapta și lipește-o de steag.",
                "Atinge cifra de sub săgeată și scrie 6. Acum apasă steagul verde de sus."],
         check="A oprit acolo unde ai arătat?",
         puzzle="Pe drum te așteaptă un pasager. Stă chiar la jumătate. Ce cifră pui sub săgeată ca să oprești lângă el?",
         answer="Numără până la trei. Câte pătrățele mai rămân până la șase? Pune 3 sub săgeată și încearcă.",
         bridge="Ține minte cum ai făcut drumul de șase pătrățele. Îl vom folosi și la cursă.",
         pages=[page("City",actor("masina","Car","Mașină",108,264,.26,flag(b("forward",6))))]),
    dict(slug="run-a-race",title="Cine ajunge primul?",short="Cursa",skill="Viteza",official="Run a Race",
         goal="Cățelul și iepurele se iau la întrecere. Au tot șase pătrățele de alergat. Azi îl ajutăm pe iepure să câștige.",
         setup="Alege parcul într-un proiect nou. Pune cățelul și iepurele în stânga, unul sub altul. Folosește grila ca să pornească de la aceeași linie.",
         steps=["Atinge poza cățelului. Îți amintești programul mașinii? Leagă steagul de săgeata spre dreapta și scrie 6.",
                "Între steag și săgeată pune blocul portocaliu pentru viteză. Alege viteza mică. Fă același drum pentru iepure, cu viteza mare.",
                "Atinge steagul de sus o singură dată. Urmărește iepurele. Unde e cățelul când iepurele trece linia?"],
         check="Iepurele a ajuns primul. Lasă și cățelul să termine. Sunt iar unul sub altul?",
         puzzle="Cățelul cere revanșa. Cum îl faci să câștige pe aceeași pistă?",
         answer="Dă-i cățelului viteza mare și iepurelui viteza mică. Lasă cifra 6 la amândoi.",
         bridge="Ține minte unde ai găsit viteza mică. O vom folosi ca să facem soarele să apună încet.",
         pages=[page("Park",actor("caine","Dog","Cățel",84,168,.32,flag(b("setspeed",0),b("forward",6))),
                     actor("iepure","Rabbit","Iepure",84,264,.34,flag(b("setspeed",2),b("forward",6))))]),
    dict(slug="sunset",title="Soarele apune",short="Apusul",skill="Ascunde",official="Sunset",
         goal="Uită-te unde se întâlnesc cerul și marea. Acolo vrem să dispară soarele.",
         setup="Alege plaja de zi și adaugă soarele. Așază mijlocul lui la două pătrățele deasupra mării.",
         steps=["Atinge poza soarelui. Pune steagul, apoi săgeata în jos cu cifra 2. Pornește. A ajuns la apă?",
                "Caută blocul mov Ascunde. Lipește-l după săgeată și apasă din nou steagul.",
                "Apasă căsuța ca să păstrezi plaja. La următoarea întâlnire vom avea nevoie de ea."],
         check="Poți urmări soarele până la apă înainte să dispară?",
         puzzle="Mi-ar plăcea să văd apusul mai încet. Cum îl prelungești dacă soarele are de mers tot două pătrățele?",
         answer="Îți amintești cățelul din cursă? Pune după steag blocul lui de viteză mică. Lasă apoi Jos 2 și Ascunde.",
         bridge="Păstrează apusul. Pe pagina următoare vom privi luna.",
         pages=[page("BeachDay",sun())]),
    dict(slug="moonrise-after-sunset",title="După soare răsare luna",short="Luna",skill="Pagina următoare",official="Moonrise after Sunset",
         goal="Soarele a apus. Hai să privim prin telescop cum urcă luna printre stele.",
         setup="Deschide plaja cu apusul. Ai nevoie de șirul Steag → Jos 2 → Ascunde. Dacă ai făcut și răsăritul și vrei să-l păstrezi, fă acest șir pe o plajă nouă.",
         steps=["Apasă + sub paginile din dreapta. Pentru pagina 2 alege decorul cu planeta cu inele. Pune luna jos, în dreapta planetei.",
                "La lună leagă steagul de săgeata în sus și pune 4. Apoi atinge poza paginii 1 și alege soarele.",
                "După Ascunde pune blocul roșu cu poza paginii 2. Apasă steagul de sus cât ești pe plajă."],
         check="Ridică degetul de pe tabletă și privește. După apus, se văd stelele și începe să urce luna?",
         puzzle="Vrei o poză cu luna la jumătatea drumului. După câte pătrățele o oprești?",
         answer="La lună schimbă Sus 4 în Sus 2. Întoarce-te pe pagina 1 și pornește de la apus.",
         bridge="Până acum ai ales soarele și luna pe pagini diferite. În pădure vei găsi ambele personaje pe aceeași pagină.",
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
         bridge="La următorul joc urmărim o minge. De câte ori o poți face să sară?",
         pages=[page("Woods",actor("liliac","Bat","Liliac",108,96,.48,flag(b("forward",4))),
                     actor("broasca","Frog","Broscuță",264,258,.37,flag(b("hop",2),b("hide"))))]),
    dict(slug="dribble-a-basketball",title="Trei driblinguri",short="Baschet",skill="Repetă de un număr de ori",official="Dribble a Basketball",
         goal="Hai la baschet! Lasă mingea să atingă podeaua de trei ori, apoi prinde-o la înălțimea de unde a pornit.",
         setup="Alege sala de sport și mingea de baschet. Lasă două pătrățele sub minge până la locul unde vrei să lovească podeaua.",
         steps=["Încearcă un dribling. La minge pune Steag → Jos 2 → Sus 2. A ajuns iar la mâna ta?",
                "Ia blocul portocaliu Repetă și lipește-l de steag. Pune ambele săgeți înăuntru: întâi Jos, apoi Sus.",
                "Scrie 3 sub Repetă. Pornește și numără cu voce tare de fiecare dată când mingea atinge podeaua."],
         check="Unde e mingea când ai ajuns cu numărătoarea la trei?",
         puzzle="Acum fă doar două driblinguri, mai încet. Mingea trebuie să urce la fel de sus. Ce schimbi?",
         answer="Pune viteza mică după steag și scrie 2 sub Repetă. Lasă ambele săgeți la 2.",
         bridge="Ai pus un dribling între brațele blocului Repetă. Acolo încape și un pas de dans.",
         pages=[page("Gym",actor("minge","Basketball","Minge",240,216,.7,flag(repeat(3,b("down",2),b("up",2)))))]),
    dict(slug="dance-party",title="Dans până la semnal",short="Dans",skill="Sunet și repetare continuă",official="Dance Party",
         goal="La fiecare Pop, broscuța face doi pași la dreapta și doi înapoi. Tu îi dai semnalul să se oprească.",
         setup="Alege teatrul și pune broscuța în mijlocul scenei. Găsești sunetul Pop la blocurile verzi.",
         steps=["Încearcă o tură. La broscuță pune Steag → Pop → Dreapta 2 → Stânga 2.",
                "La capăt lipește blocul roșu Repetă mereu, cel cu săgeata rotundă. Pornește și bate din palme când auzi Pop.",
                "După trei ture, atinge butonul roșu Stop de sus."],
         check="La fiecare Pop, broscuța pornește iar din mijlocul scenei. Ai reușit să o oprești acolo?",
         puzzle="La spectacol ai ambele mâini ocupate cu aplauzele. Cum faci broscuța să se oprească singură după trei ture?",
         answer="Scoate blocul roșu de la capăt. Pune Repetă 3 după steag, ca la baschet. Așază în el sunetul și ambele săgeți.",
         bridge="În parc, vom da semnalul altfel. Un personaj îi va trimite celuilalt un plic.",
         pages=[page("Theatre",actor("broasca","Frog","Broscuță",216,240,.42,flag(b("playsnd","pop.mp3"),b("forward",2),b("back",2),b("forever"))))]),
    dict(slug="meet-and-greet",title="Ne întâlnim în parc",short="Salutul",skill="Un mesaj între personaje",official="Meet and Greet",
         goal="Cățelul îl vede pe iepure în parc. Se apropie și spune «Salut!». Cum află iepurele că e rândul lui să vorbească?",
         setup="Alege parcul. Pune cățelul în stânga. De la el numără opt pătrățele spre dreapta și așază acolo iepurele, la aceeași înălțime.",
         steps=["La cățel pune Steag → Dreapta 4. Adaugă balonul mov Spune, atinge textul din el și scrie «Salut!».",
                "După balon pune plicul închis din grupa galbenă. Atinge săgeata de sub plic și alege portocaliu.",
                "La iepure pune plicul deschis de aceeași culoare și un balon cu «Bună!». Apasă steagul."],
         check="Citește salutul cățelului. Cine răspunde?",
         puzzle="Iepurele se bucură că și-a întâlnit prietenul. Îl faci să sară înainte să spună «Bună!»?",
         answer="La iepure pune Sări 2 chiar între plic și balon. Pornește întâlnirea de la steag.",
         bridge="Salvează parcul. Data viitoare, iepurele îi va trimite și el un plic cățelului.",
         pages=[greeting()]),
    dict(slug="conversation",title="Vii la joacă?",short="Dialogul",skill="Două culori, trei replici",official="Conversation",
         goal="Azi jucăm o scenetă. Cățelul întreabă «Jucăm?», iepurele răspunde «Da!», iar cățelul spune «Hai!».",
         setup="Deschide parcul în care s-au salutat. Dacă vrei să păstrezi jocul cu mingea, alege un parc nou. Pune iepurele la opt pătrățele în dreapta cățelului.",
         steps=["Lasă cățelul să meargă patru pași, să spună «Jucăm?» și să trimită portocaliu. La iepure, după plicul deschis portocaliu, pune balonul «Da!».",
                "După «Da!», iepurele trimite albastru. Fă-i cățelului un șir nou cu plicul deschis albastru și balonul «Hai!».",
                "Alege cu un coleg cine citește cățelul și cine citește iepurele. Apasă steagul și spuneți replicile când apar."],
         check="Ai citit toate cele trei replici? Cine a vorbit de două ori?",
         puzzle="Iepurele mai are ceva de spus: «La minge!». Cum îi dai cuvântul după «Hai!»?",
         answer="După «Hai!» cățelul trimite verde. Fă un șir nou la iepure cu plicul deschis verde și balonul «La minge!».",
         bridge="La ștafetă, următorul alergător va aștepta un plic, așa cum a așteptat iepurele să-i vină rândul.",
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
<p class="target">{escape(mission.check)}</p>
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
<p class="jump"><a href="#atelier">Atelier și puzzle</a> · <a href="#rezerva-1">Dacă mai ai timp</a></p>
<details class="help schedule"><summary>Pentru profesor · Cum împărțim ora</summary>
<p><b>0–20 min.</b> Arată pe proiector unde găsesc primul bloc. Lasă copiii să așeze personajele și să încerce programul pe tabletele lor. <b>20–28 min.</b> Citește prima provocare. Întreabă ce ar schimba înainte să le arăți soluția.
<b>28–40 min.</b> Lucrați la „{missions[0][2].title}”. <b>40–55 min.</b> Rezolvați „{missions[1][2].title}”.
<b>55–60 min.</b> Invită un copil să arate ce a schimbat și să pornească proiectul. Încheiați cu salvarea. Poți folosi rezervele cu cei care au terminat sau le poți păstra pentru ora următoare.</p></details>
<div class="work"><div><h2>Pregătește scena</h2><p>{a["setup"]}</p>{controls}<h2>Pune blocurile</h2><ol class="steps">{steps}</ol></div><div>{images}</div></div>
<div class="check"><p>{a["check"]}</p></div>
<details class="help"><summary>Arată blocurile, personaj cu personaj</summary>{examples}
<a href="solutie.sjr" download>Descarcă exemplul pentru ScratchJr (.sjr)</a></details>
<section class="challenge"><h2>Prima provocare</h2><p>{a["puzzle"]}</p><details><summary>Un indiciu și soluția</summary><p>{a["answer"]}</p></details></section>
<section class="workshop"><h2>Mai încearcă ceva</h2><p>Păstrează proiectul deschis. Vei adăuga blocuri la ce ai făcut deja.</p>
{"".join(mission_cards[:2])}<h2>Dacă mai ai timp</h2><p>Începe cu prima rezervă. Vei folosi ce ai construit și la a doua.</p>{"".join(mission_cards[2:])}</section>
<p>{a["bridge"]}</p><nav class="turn" aria-label="Parcurs">{previous}{following}</nav>'''
    credit = f'Adaptare în română după <a href="{SOURCE}/{a["slug"]}">{escape(a["official"])}</a>, DevTech Research Group, Boston College. Atelierul, puzzle-ul și rezervele au fost create pentru acest curs. <a href="{LICENSE}">CC BY-SA 4.0</a>.'
    return frame(a["title"], "../", body, credit)


def render_menu():
    cards = ''.join(f'''<li><a class="card" href="{folder(i)}/index.html"><img loading="lazy" src="{folder(i)}/scena-1.jpg" width="480" height="360" alt=""><div><span class="kicker">Tutorial {i+1}</span><h2>{a["title"]}</h2><p>{a["skill"]}</p></div></a></li>''' for i,a in enumerate(activities))
    body = f'''
<div class="kicker">Primii pași pe tabletă</div><h1>Tutoriale ScratchJr</h1>
<p class="lead">Deschide ScratchJr pe tabletă. Astăzi încercăm să conducem o mașină prin oraș. Cât de departe crezi că merge dacă îi dai șase pași?</p>
<a class="start" href="{folder(0)}/index.html">Începe cu mașina →</a>
<details class="help schedule"><summary>Pentru profesor · Prima oră pe tablete (60 min)</summary>
<p>Ține fișa pe proiector, ca elevii să poată rămâne în ScratchJr pe tablete. Pentru prima oră e suficient să aleagă singuri mașina, să lipească două blocuri, să schimbe distanța și să-și găsească din nou proiectul.</p>
<ul><li><b>0–10 min.</b> Arată căsuța, proiectul nou și bifa. Fiecare copil deschide orașul și adaugă mașina.</li>
<li><b>10–20 min.</b> Construiește pe proiector un bloc pe rând. Copiii pornesc mașina și arată unde s-a oprit.</li>
<li><b>20–28 min.</b> Întreabă unde ar opri mașina la jumătatea drumului. Un copil poate arăta locul pe grilă, iar altul poate încerca cifra pe tabletă.</li>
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
