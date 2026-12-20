"""One pre-positioned stage for all the ScratchJr races."""
from copy import deepcopy
from html import escape

from gallery_sizes import size_list
from tutorial_missions import Mission
from tutorial_rides import answers, classroom_view, tablet_intro, BUS


def rematch(sj, activity):
    def run(speed):
        return sj.script("onflag", sj.b("setspeed", speed), sj.b("forward", 6))
    mission = Mission("Revanșa cățelului", "Cum îl faci pe cățel să câștige?", activity["answer"],
                      {"caine": [run(2)], "iepure": [run(0)]})
    pages = deepcopy(activity["pages"])
    for sprite in pages[0]["sprites"]:
        sprite["scripts"] = mission.programs[sprite["id"]]
    return "revansa", "A doua cursă", mission, pages


def render_race(folder, activity, missions, figures, frame, previous, following, source, license_url):
    images = {}
    first = figures(activity["pages"], images)
    cards = []
    for key, label, mission, pages in missions:
        programs = figures(pages, images, key+"-")
        if key == "puzzle":
            puzzle_programs = programs
        cards.append(f'''<article class="mission" id="{key}">
<h3><span>{label}</span> {escape(mission.title)}</h3>
<p>{escape(mission.task)}</p><p class="target">{escape(mission.check)}</p>
<div data-model="{key}">{programs}</div></article>''')
    intro = tablet_intro(folder, "Cursa", "cățelul și iepurele",
                         "Cățelul și iepurele așteaptă în stânga parcului.")
    grid = size_list(activity["pages"][0]["sprites"], resize=False, grid=("solutie",1))
    solutions = answers(folder, "Cine câștigă la final?", puzzle_programs + """
<p>Cățelul conduce la jumătatea cursei. Când încetinește, iepurele îl depășește și sare primul.</p>""",
                        [("solutie","Prima cursă"), ("revansa","Revanșa"), ("atelier","Săritura"),
                         ("puzzle","Puzzle greu"), ("rezerva-1","Înapoi la start"), ("rezerva-2","Frânarea")])
    body = f'''<div class="race-course">
<div class="kicker">Tutorial 2 din 9</div><h1>{activity["title"]}</h1>
<p class="lead">{activity["goal"]}</p>
<nav class="jump"><a href="#start">Prima cursă</a> · <a href="#revansa">Revanșa</a> · <a href="#puzzle">Puzzle</a> · <a href="#rezerva-1">Rezerve</a> · <a href="#solutii">Soluții</a> · <a href="Fisa_tutorial_02.pdf">Fișa PDF</a></nav>
{intro}
<section class="work grid-setup" id="start"><h2>Prima cursă</h2>
<p>Amândoi sunt la start. Dacă ai mutat un personaj, verifică grila.</p>{grid}</section>
<div class="speed"><div><h3>Alege viteza</h3>
<p>Leagă blocul portocaliu cu alergătorul de steagul verde. Apasă triunghiul de sub bloc.</p>
<p>Alege prima viteză pentru cățel și ultima pentru iepure.</p></div>
<figure><a href="import/viteze.png"><img src="import/viteze.png" alt="Meniul deschis sub blocul de viteză"></a>
<figcaption>Mică · Medie · Mare</figcaption></figure></div>
<div class="help">{first}<p>{activity["check"]}</p></div>
<p class="reset">Înainte de fiecare cursă, apasă săgeata de revenire de sus, apoi steagul verde.</p>
<section class="workshop">{''.join(cards)}</section>
{solutions}
<nav class="turn" aria-label="Parcurs">{previous}{following}</nav></div>'''
    credit = f'Adaptare după <a href="{source}/{activity["slug"]}">{activity["official"]}</a>, DevTech Research Group, Boston College. <a href="{license_url}">CC BY-SA 4.0</a>.'
    html = frame(activity["title"], "../", body.replace(' loading="lazy"', ''), credit)
    return classroom_view(html, f"../{BUS}/import/import.css", "cursa.css")
