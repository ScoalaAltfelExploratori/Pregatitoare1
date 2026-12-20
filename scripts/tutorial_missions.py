"""Cumulative, editable missions for the introductory tablet activities."""
from copy import deepcopy
from dataclasses import dataclass


@dataclass
class Mission:
    title: str
    task: str
    check: str
    programs: dict
    actors: tuple = ()   # (one-based page number, sprite)
    pages: tuple = ()


STAGES = (("atelier", "Atelier"), ("puzzle", "Puzzle greu"), ("rezerva-1", "Rezerva 1"), ("rezerva-2", "Rezerva 2"))


def build_sequence(base_pages, missions):
    pages = deepcopy(base_pages)
    for page in pages:
        page["sprites"] = list(page["sprites"])
    stages = list(STAGES)
    if base_pages[0].get("focus") == "autobuz":
        stages.insert(1, ("ana", "Coborârea"))
    for (key, label), mission in zip(stages, missions, strict=True):
        pages.extend(deepcopy(mission.pages))
        for number, actor in mission.actors:
            pages[number-1]["sprites"].append(deepcopy(actor))
        actors = {s["id"]: s for page in pages for s in page["sprites"]}
        for actor_id, scripts in mission.programs.items():
            actors[actor_id]["scripts"] = scripts
        snapshot = deepcopy(pages)
        for scene in snapshot:
            for sprite in scene["sprites"]:
                if len(sprite["scripts"]) == 3:
                    # Keep the third trigger visible beside the short second strip on tablets.
                    sprite["scripts"][2]["position"] = (460, 115)
        yield key, label, mission, snapshot


def mission_catalog(sj):
    b, repeat = sj.b, sj.repeat
    def flag(*actions): return sj.script("onflag", *actions)
    def tap(*actions): return sj.script("onclick", *actions)
    def hears(color, *actions): return sj.script("onmessage", *actions, color=color)
    def forward(n): return b("forward", n)
    def back(n): return b("back", n)
    def up(n): return b("up", n)
    def down(n): return b("down", n)
    def wait(n): return b("wait", n)
    def hop(n): return b("hop", n)
    def speed(n): return b("setspeed", n)
    def say(text): return b("say", text)
    def send(color): return b("message", color)
    def pop(): return b("playsnd", "pop.mp3")
    def new_page(background, actor): return dict(background=background+".svg", sprites=[actor])

    pickup = [forward(6), send("Orange")]
    to_school = [*pickup, forward(8), send("Blue")]
    two_stops = [*pickup, forward(4), send("Red"), forward(4), send("Blue")]
    board = hears("Orange", down(1), b("hide"))
    get_off = hears("Blue", forward(8), b("show"), up(1))
    dan_off = hears("Red", forward(4), b("show"), up(1))
    enter_school = hears("Yellow", hop(1), b("hide"))
    race_dog = flag(speed(2), forward(3), speed(0), forward(3), hop(1))
    race_rabbit = flag(speed(1), forward(6), hop(1))
    sunset = [speed(0), down(2), wait(10), pop(), b("hide")]
    moon_photo = [up(2), pop(), wait(10), up(2)]
    patrol = flag(forward(4), wait(10), back(4), send("Orange"))
    frog_safe = hears("Orange", b("show"), hop(1))
    dribble = [down(2), up(2)]
    travelling_ball = flag(repeat(3, *dribble, forward(1)), pop())
    dance = [pop(), forward(2), back(2)]
    frog_dance = flag(repeat(3, *dance), hop(2))
    frog_duet = flag(repeat(3, forward(2), back(2)), hop(2), pop())
    rabbit_dance = flag(repeat(3, back(2), forward(2)), hop(2))
    invite = flag(forward(2), say("Pasezi?"), send("Orange"))
    pass_ball = hears("Orange", back(2), say("Prinde!"), send("Blue"))
    last_line = hears("Green", say("La minge!"), hop(1))
    gym_ball = sj.actor("baschet","Basketball",216,216,flag(repeat(2,*dribble)),scale=.7,name="Minge de baschet")
    return {
        "drive-across-the-city": [
            Mission("Ana urcă", "Trimite portocaliu când oprești lângă Ana.",
                    "Ana așteaptă să oprească autobuzul?",
                    {"autobuz":[flag(*pickup)], "ana":[board]}),
            Mission("Ana coboară", "Mai sunt 8 pași până la școală.",
                    "O vezi pe Ana în dreapta școlii?",
                    {"autobuz":[flag(*to_school)], "ana":[board,get_off]}),
            Mission("Două opriri la școală", "Dan coboară în stânga școlii, iar Ana în dreapta.",
                    "Dan rămâne pe loc când autobuzul pleacă mai departe?",
                    {"autobuz":[flag(*two_stops)], "dan":[board,dan_off]},
                    actors=((1,sj.actor("dan","Boy2",156,204,scale=.20,name="Dan")),)),
            Mission("Înapoi la garaj", "Întoarce autobuzul gol cu o singură săgeată.",
                    "Câți pași ai mers în total? Adaugă întoarcerea după plicul albastru.",
                    {"autobuz":[flag(*two_stops,back(14))]}),
            Mission("Sună de intrare", "La școală, pune sunetul Pop și trimite un plic galben.",
                    "Adaugă câte un șir nou la fiecare copil. Când autobuzul ajunge la garaj, atinge școala. Intră amândoi?",
                    {"scoala":[tap(pop(),send("Yellow"))], "ana":[board,get_off,enter_school], "dan":[board,dan_off,enter_school]})],
        "run-a-race": [
            Mission("Săritura de la sosire", "Păstrează vitezele de la revanșă. Adaugă câte o săritură după cei 6 pași.",
                    "Cine sare primul?", {"caine":[flag(speed(2),forward(6),hop(1))], "iepure":[flag(speed(0),forward(6),hop(1))]}),
            Mission("Cine conduce după 3 pași?", "Cățelul aleargă repede 3 pași, apoi încet încă 3. Iepurele merge cu viteză medie tot drumul.",
                    "Cine ajunge primul la sosire?", {"caine":[race_dog], "iepure":[race_rabbit]}),
            Mission("Înapoi la start", "Adaugă un șir nou la câștigător. După cursă, atinge-l ca să se întoarcă la start.",
                    "Cine a rămas la sosire?", {"iepure":[race_rabbit,tap(back(6))]}),
            Mission("Antrenament de frânare", "La cățel, începe un șir nou cu degetul. La sosire, atinge cățelul. Se întoarce repede 2 pași și revine încet.",
                    "Se oprește în același loc?",
                    {"caine":[race_dog,tap(speed(2),back(2),speed(0),forward(2))]})],
        "sunset": [
            Mission("Fotografia de la orizont", "Coboară soarele încet. La apă, așteaptă o secundă și fă o poză cu Pop.",
                    "Auzi Pop înainte să dispară soarele?", {"soare":[flag(*sunset)]}),
            Mission("Noaptea dintre două fotografii", "Ascunde soarele două secunde, apoi fă-l să răsară singur.",
                    "De unde începe să urce?", {"soare":[flag(*sunset,wait(20),b("show"),up(2))]}),
            Mission("Fotografie la răsărit", "Mai fă o poză după primul pas în sus. Apoi continuă răsăritul.",
                    "Unde e soarele la al doilea Pop?",
                    {"soare":[flag(*sunset,wait(20),b("show"),up(1),wait(10),pop(),up(1))]}),
            Mission("Barca din fotografie", "Adaugă barca pe apă. Pornește apusul și atinge barca la momentul potrivit.",
                    "La primul Pop, e barca sub soare?",
                    {}, actors=((1,sj.actor("barca","Boat2",204,164,tap(forward(4)),scale=.20,name="Barcă")),))],
        "moonrise-after-sunset": [
            Mission("Două etape prin telescop", "Pe pagina 2, oprește luna la jumătate. Fă o poză cu Pop și continuă după o secundă.",
                    "Unde ajunge luna după pauză?", {"luna":[flag(*moon_photo)]}),
            Mission("Albumul clasei", "Adaugă pagina 3 cu sala de clasă și un cățel. Când luna ajunge sus, treci în clasă.",
                    "Pornește de pe plajă. Ce spune cățelul?",
                    {"luna":[flag(*moon_photo,b("gotopage",3))]}, pages=(new_page("Classroom",sj.actor("fotograf","Dog",240,240,flag(say("Am poza!")),scale=.40,name="Fotograf")),)),
            Mission("Mai arată-ne o dată!", "La atingerea cățelului, întoarce-te pe plajă.",
                    "După încă un apus, ajungi iar în clasă?",
                    {"fotograf":[flag(say("Am poza!")),tap(b("gotopage",1))]}),
            Mission("Album cu două cadre", "Mai fă o poză când luna ajunge sus. Schimbă replica din clasă.",
                    "Câte sunete Pop ai auzit?",
                    {"luna":[flag(*moon_photo,pop(),wait(10),b("gotopage",3))], "fotograf":[flag(say("Două poze!")),tap(b("gotopage",1))]})],
        "spooky-forest": [
            Mission("Curaj, broscuțo!", "Arată broscuța după două secunde. La atingere, întoarce liliacul în copac.",
                    "Cine revine fără ajutor?",
                    {"liliac":[flag(forward(4)),tap(back(4))],"broasca":[flag(hop(2),b("hide"),wait(20),b("show"))]}),
            Mission("Semnalul că pădurea e liberă", "După o secundă, întoarce liliacul în copac. De acolo, cheamă broscuța cu plicul portocaliu.",
                    "Când iese broscuța?", {"liliac":[patrol], "broasca":[flag(hop(2),b("hide")),frog_safe]}),
            Mission("De-a v-ați ascunselea", "După zbor, atinge broscuța ca să se ascundă. Atinge liliacul ca s-o chemi înapoi.",
                    "Poți repeta jocul fără steag?", {"liliac":[patrol,tap(send("Orange"))],"broasca":[flag(hop(2),b("hide")),frog_safe,tap(b("hide"))]}),
            Mission("Încă un animal ascultă", "Adaugă o pasăre. La același plic portocaliu, fă-o să sară și să scoată un Pop.",
                    "Atinge broscuța, apoi liliacul. Cine primește plicul?",
                    {},actors=((1,sj.actor("pasare","Bird",342,144,hears("Orange",hop(1),pop()),scale=.35,name="Pasăre")),))],
        "dribble-a-basketball": [
            Mission("Fluierul de final", "Fă două driblinguri lente. Pune un singur Pop la final.",
                    "Se aude după a doua urcare?", {"minge":[flag(speed(0),repeat(2,*dribble),pop())]}),
            Mission("Driblează în mers", "După fiecare dribling, înaintează un pas. Repetă de trei ori.",
                    "Câte pătrățele a parcurs mingea?",
                    {"minge":[travelling_ball]}),
            Mission("Drumul de întoarcere", "După semnal, atinge mingea. Adu-o înapoi din trei driblinguri.",
                    "A revenit la locul de plecare?",
                    {"minge":[travelling_ball,tap(repeat(3,*dribble,back(1)))]}),
            Mission("Ascultă podeaua", "La dus, pune Pop când mingea atinge podeaua. La întors, păstrează liniștea.",
                    "Câte sunete auzi?",
                    {"minge":[flag(repeat(3,down(2),pop(),up(2),forward(1))),tap(repeat(3,*dribble,back(1)))]})],
        "dance-party": [
            Mission("Salutul de final", "După trei ture, fă broscuța să salute printr-o săritură.",
                    "De câte ori sare?", {"broasca":[frog_dance]}),
            Mission("Duet în oglindă", "Adaugă iepurele. Apropie și depărtează dansatorii de trei ori. La final, fă-i să sară împreună.",
                    "Se aude un singur Pop?",
                    {"broasca":[frog_duet]},actors=((1,sj.actor("iepure","Rabbit",408,240,rabbit_dance,scale=.35,name="Iepure")),)),
            Mission("Solo la cererea publicului", "După duet, atinge broscuța pentru o săritură mare sau iepurele pentru două mici.",
                    "Dansează doar cel ales?",
                    {"broasca":[frog_duet,tap(hop(3))], "iepure":[rabbit_dance,tap(repeat(2,hop(1)))]}),
            Mission("Bis cu ecou", "După săritură, broscuța trimite portocaliu. Iepurele răspunde cu două sărituri.",
                    "Atinge doar broscuța. Cine sare al doilea?",
                    {"broasca":[frog_duet,tap(hop(3),send("Orange"))],"iepure":[rabbit_dance,hears("Orange",repeat(2,hop(1)))]})],
        "meet-and-greet": [
            Mission("Amândoi ies în întâmpinare", "Fă cățelul să înainteze 2 pași și să salute. Iepurele se apropie, sare și răspunde.",
                    "Când pornește iepurele?",
                    {"caine":[flag(forward(2),say("Salut!"),send("Orange"))], "iepure":[hears("Orange",back(2),hop(2),say("Bună!"))]}),
            Mission("Prima pasă", "Adaugă mingea. Cățelul cere pasa. După „Prinde!”, iepurele trimite albastru mingii.",
                    "Ajunge mingea la cățel?",
                    {"caine":[invite], "iepure":[pass_ball]}, actors=((1,sj.actor("minge","Ball",240,253,hears("Blue",back(4)),scale=.30,name="Minge")),)),
            Mission("Se aude prinderea", "Pune Pop la sfârșitul pasei.",
                    "Unde e mingea când auzi sunetul?", {"minge":[hears("Blue",back(4),pop())]}),
            Mission("Dă pasa înapoi", "La atingere, trimite mingea înapoi cu un Pop la sosire.",
                    "Atinge mingea când ajunge la cățel.",
                    {"minge":[hears("Blue",back(4),pop()),tap(forward(4),pop())]})],
        "conversation": [
            Mission("Ultimul cuvânt", "După „Hai!”, dă-i iepurelui ultima replică și o săritură.",
                    "Citiți pe rând cele patru replici.",
                    {"caine":[flag(forward(4),say("Jucăm?"),send("Orange")),hears("Blue",say("Hai!"),send("Green"))],
                     "iepure":[hears("Orange",say("Da!"),send("Blue")),last_line]}),
            Mission("De la vorbe la joc", "Pe pagina 2 adaugă sala de sport și mingea. După săritura iepurelui, treci în sală.",
                    "Pornește din parc. Câte driblinguri vezi?",
                    {"iepure":[hears("Orange",say("Da!"),send("Blue")),hears("Green",say("La minge!"),hop(1),b("gotopage",2))]},
                    pages=(new_page("Gym",gym_ball),)),
            Mission("Alege momentul aruncării", "După driblinguri, atinge mingea ca s-o arunci. Pune Pop sus și adu mingea înapoi.",
                    "Așteaptă mingea atingerea ta?",
                    {"baschet":[flag(repeat(2,*dribble)),tap(up(2),pop(),down(2))]}),
            Mission("Încă o partidă", "Adaugă un cățel în sala de sport. La atingere, întoarce-te în parc.",
                    "Încearcă pe rând mingea și cățelul.",
                    {}, actors=((2,sj.actor("antrenor","Dog",360,252,tap(b("gotopage",1)),scale=.30,name="Cățelul din sală")),))]
    }
