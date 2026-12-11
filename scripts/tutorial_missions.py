"""Cumulative, editable missions for the introductory tablet activities."""
from copy import deepcopy
from dataclasses import dataclass


@dataclass
class Mission:
    title: str
    task: str
    hint: str
    check: str
    programs: dict
    actors: tuple = ()   # (one-based page number, sprite)
    pages: tuple = ()


STAGES = (("atelier", "Atelier"), ("puzzle", "Puzzle greu"), ("rezerva-1", "Rezerva 1"), ("rezerva-2", "Rezerva 2"))


def build_sequence(base_pages, missions):
    pages = deepcopy(base_pages)
    for page in pages:
        page["sprites"] = list(page["sprites"])
    for (key, label), mission in zip(STAGES, missions, strict=True):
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

    stops = [forward(3), wait(10), forward(3)]
    bus_route = flag(*stops, wait(10), back(6))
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
            Mission("Două stații pe aceeași stradă", "Stația pasagerului e la 3 pătrățele. Capătul liniei e la 6. Oprește o secundă la pasager, apoi du-l la capăt.",
                    "Păstrează primii trei pași. Între cele două porțiuni pune ceasul portocaliu la 10. În ScratchJr, 10 înseamnă o secundă.",
                    "Poți arăta mașina oprită la jumătate. Pleacă singură și ajunge la șase pătrățele de start.", {"masina":[flag(*stops)]}),
            Mission("Înapoi la garaj", "După cele două stații, șoferul lasă pasagerul să coboare o secundă și revine la garaj dintr-o singură mișcare.",
                    "Numără tot drumul de dus: 3 și încă 3. Ce săgeată te duce exact la plecare?",
                    "Vezi două opriri. La sfârșit, centrul mașinii este exact pe coloana de start.", {"masina":[bus_route]}),
            Mission("Cursa la cerere", "După ce ajunge la garaj, atinge mașina. Du un pasager numai până la prima stație, așteaptă și revino.",
                    "Adaugă un șir separat care începe cu degetul galben. Păstrează turul de la steag.",
                    "O atingere face un tur scurt de trei pătrățele dus și trei întors. Îl poți cere încă o dată.", {"masina":[bus_route,tap(forward(3), wait(10), back(3))]}),
            Mission("Linia expres", "Transformă cursa de la atingere într-un expres până la capătul liniei. Fă un Pop la sosire, apoi revino.",
                    "Modifică numai șirul cu degetul. La dus și la întors folosește toată lungimea străzii.",
                    "De la steag oprește la pasager. De la atingere trece direct la capăt, face Pop și vine la garaj.",
                    {"masina":[bus_route,tap(forward(6), pop(), wait(10), back(6))]})],
        "run-a-race": [
            Mission("Săritura de la sosire", "Organizează revanșa: cățelul aleargă repede, iepurele încet. Fiecare sare o dată chiar când trece linia.",
                    "Adaugă săritura după cei șase pași în ambele programe. Cine va sări primul?",
                    "Cățelul sare cât timp iepurele mai aleargă. La final sunt pe aceeași coloană.", {"caine":[flag(speed(2),forward(6),hop(1))], "iepure":[flag(speed(0),forward(6),hop(1))]}),
            Mission("Câștigă cel care păstrează ritmul", "Cățelul conduce la jumătate, dar obosește. Fă iepurele să câștige mergând cu aceeași viteză tot drumul.",
                    "La cățel împarte pista în 3 și 3: întâi foarte repede, apoi foarte încet. Încearcă viteza mijlocie la iepure.",
                    "Cățelul trece primul de jumătate. Iepurele îl depășește și sare primul la sosire.", {"caine":[race_dog], "iepure":[race_rabbit]}),
            Mission("Turul câștigătorului", "După finish, cheamă câștigătorul înapoi la start atingându-l. Celălalt așteaptă la linie.",
                    "Iepurele a alergat șase pași la dreapta. Adaugă la el un șir cu degetul galben și drumul invers.",
                    "La o atingere, iepurele revine singur pe coloana de plecare.", {"iepure":[race_rabbit,tap(back(6))]}),
            Mission("Antrenament de frânare", "Cățelul mai are un exercițiu la linia de sosire. La atingere, să facă doi pași rapizi înapoi și doi lenți până la linie.",
                    "În șirul de atingere pune fiecare bloc de viteză înaintea săgeții pe care o controlează.",
                    "Cățelul se retrage repede și revine încet, exact la finish. Îi poți cere încă o probă.",
                    {"caine":[race_dog,tap(speed(2),back(2),speed(0),forward(2))]})],
        "sunset": [
            Mission("Fotografia de la orizont", "Fotograful vrea o poză când soarele atinge apa. Coboară-l lent, ține-l pe loc o secundă, apoi fă Pop și ascunde-l.",
                    "Ceasul portocaliu la 10 ține soarele o secundă în cadru. Declanșatorul aparatului este sunetul Pop.",
                    "Soarele este vizibil în timpul pauzei. Auzi o singură fotografie înainte să dispară.", {"soare":[flag(*sunset)]}),
            Mission("Noaptea dintre două fotografii", "Dintr-o singură pornire, arată apusul și răsăritul. Între ele, plaja rămâne două secunde fără soare.",
                    "După Ascunde pune ceasul la 20, apoi blocul mov Arată. Inversează drumul de la apus.",
                    "Poți număra până la doi cât soarele e ascuns. Reapare la orizont și urcă de unde a plecat.", {"soare":[flag(*sunset,wait(20),b("show"),up(2))]}),
            Mission("Fotografie la răsărit", "Dimineața, surprinde soarele la jumătatea urcării. Oprește-l acolo și fă a doua fotografie.",
                    "Împarte urcarea de două pătrățele în două săgeți de câte unu. Pune al doilea Pop între ele.",
                    "Auzi un Pop la apus și altul la un pătrățel deasupra orizontului. Soarele încheie sus.",
                    {"soare":[flag(*sunset,wait(20),b("show"),up(1),wait(10),pop(),up(1))]}),
            Mission("Barca din fotografie", "Adaugă barca din bibliotecă în stânga soarelui, pe apă. La atingere, comandă-i să traverseze patru pătrățele. Alege momentul ca s-o prinzi în poză.",
                    "Pune barca la patru coloane în stânga soarelui. Atinge-o când începe apusul și urmărește unde este la Pop.",
                    "Soarele își urmează programul. Tu alegi când pleacă barca, iar aceasta ajunge sub soare.",
                    {}, actors=((1,sj.actor("barca","Boat2",204,164,tap(forward(4)),scale=.18,name="Barcă")),))],
        "moonrise-after-sunset": [
            Mission("Două etape prin telescop", "Luna urcă două pătrățele pentru o fotografie, apoi încă două. Fă un Pop și lasă fotografia pe ecran o secundă.",
                    "Pe pagina 2 pornește de la urcarea scurtă de doi pași. După fotografie mai ai jumătate din drum.",
                    "După apus, luna se oprește o dată la mijloc, apoi ajunge la patru pătrățele deasupra pornirii.", {"luna":[flag(*moon_photo)]}),
            Mission("Albumul clasei", "Fă o a treia pagină cu sala de clasă și un cățel. Când luna termină de urcat, deschide automat albumul. Cățelul anunță «Am poza!».",
                    "Adaugă mai întâi pagina cu +. Vei găsi apoi miniatura paginii 3 la blocurile roșii de pe pagina 2.",
                    "Un singur steag pe pagina 1 pornește plaja, telescopul și apoi clasa. Replica apare abia în clasă.",
                    {"luna":[flag(*moon_photo,b("gotopage",3))]}, pages=(new_page("Classroom",sj.actor("fotograf","Dog",240,240,flag(say("Am poza!")),scale=.38,name="Fotograf")),)),
            Mission("Mai arată-ne o dată!", "Când fotograful a terminat de vorbit, atinge-l ca să revezi apusul și poza.",
                    "Pe pagina 3, fotograful are și un program cu degetul galben care te trimite pe pagina 1.",
                    "Povestea așteaptă în clasă. O atingere pe cățel o pornește din nou și te aduce iar la album.",
                    {"fotograf":[flag(say("Am poza!")),tap(b("gotopage",1))]}),
            Mission("Album cu două cadre", "Fotografiază luna și la capătul urcării. Lasă o secundă pentru al doilea cadru, apoi anunță în clasă câte poze ai.",
                    "Pe pagina 2, al doilea Pop vine după a doua săgeată în sus. Schimbă și balonul fotografului de pe pagina 3.",
                    "Se aud două fotografii în telescop. În clasă, cățelul spune «Două poze!».",
                    {"luna":[flag(*moon_photo,pop(),wait(10),b("gotopage",3))], "fotograf":[flag(say("Două poze!")),tap(b("gotopage",1))]})],
        "spooky-forest": [
            Mission("Curaj, broscuțo!", "Broscuța sare în ascunzătoare când începe zborul. După două secunde prinde curaj și se arată. La atingere, liliacul se întoarce în copac.",
                    "Continuă firul broscuței după Ascunde cu Așteaptă 20 și Arată. Folosește drumul de întoarcere al liliacului de la prima provocare.",
                    "Broscuța reapare singură. Liliacul așteaptă atingerea ca să revină acasă.",
                    {"liliac":[flag(forward(4)),tap(back(4))],"broasca":[flag(hop(2),b("hide"),wait(20),b("show"))]}),
            Mission("Semnalul că pădurea e liberă", "Liliacul patrulează și revine singur. Broscuța așteaptă în ascunzătoare până când patrula e acasă.",
                    "Mută drumul înapoi din firul de atingere la sfârșitul patrulei. După întoarcere, liliacul trimite portocaliu. La broscuță scoate ceasul: un fir nou cu plic deschis o arată și o face să sară.",
                    "La întoarcere, liliacul ajunge în copac înainte ca broscuța să reapară și să sară.", {"liliac":[patrol], "broasca":[flag(hop(2),b("hide")),frog_safe]}),
            Mission("De-a v-ați ascunselea", "După patrulare, atinge broscuța ca să se ascundă. Atinge liliacul când vrei să o chemi afară.",
                    "Adaugă câte un fir cu degetul galben. Broscuța se ascunde. Liliacul poate trimite din nou semnalul cunoscut.",
                    "Poți juca de două ori la rând: atingi broscuța, apoi liliacul, iar broscuța reapare.", {"liliac":[patrol,tap(send("Orange"))],"broasca":[flag(hop(2),b("hide")),frog_safe,tap(b("hide"))]}),
            Mission("Încă un animal ascultă", "Adaugă o pasăre pe o creangă. Când pădurea e liberă, pasărea sare și face Pop, iar broscuța iese.",
                    "Pune la pasăre același plic deschis portocaliu pe care îl are broscuța. Amândouă pot asculta același semnal.",
                    "La un singur semnal de la liliac vezi două reacții și auzi un Pop.",
                    {},actors=((1,sj.actor("pasare","Bird",342,144,hears("Orange",hop(1),pop()),scale=.33,name="Pasăre")),))],
        "dribble-a-basketball": [
            Mission("Fluierul de final", "Fă două driblinguri lente. Antrenorul fluieră o singură dată când mingea a revenit sus a doua oară.",
                    "Folosește Pop pentru fluier. Unde îl pui ca să se audă o singură dată: în interiorul sau după buclă?",
                    "Numeri două atingeri ale podelei, apoi un singur Pop.", {"minge":[flag(speed(0),repeat(2,*dribble),pop())]}),
            Mission("Driblează în mers", "Străbate trei pătrățele cu trei driblinguri. Avansează câte un pas după fiecare revenire a mingii și fluieră la final.",
                    "În bucla Repetă 3 pune și săgeata spre dreapta, după cele două săgeți verticale. Poți folosi viteza normală.",
                    "Mingea atinge podeaua în trei locuri diferite și se oprește sus, la trei coloane spre dreapta.",
                    {"minge":[travelling_ball]}),
            Mission("Drumul de întoarcere", "După fluier, atinge mingea. Adu-o înapoi cu tot atâtea driblinguri.",
                    "Dă-i un al doilea fir. În bucla de întoarcere schimbă numai direcția pasului orizontal.",
                    "După steag și o atingere numeri șase driblinguri. Mingea ajunge la locul inițial.",
                    {"minge":[travelling_ball,tap(repeat(3,*dribble,back(1)))]}),
            Mission("Ascultă podeaua", "Sonorizează fiecare atingere a podelei pe drumul de dus. Clasa trebuie să poată număra driblingurile cu ochii închiși.",
                    "Mută Pop în buclă, exact între Jos și Sus. Păstrează întoarcerea de la atingere.",
                    "La steag se aud trei sunete, câte unul jos. La întoarcere mingea face trei driblinguri în liniște.",
                    {"minge":[flag(repeat(3,down(2),pop(),up(2),forward(1))),tap(repeat(3,*dribble,back(1)))]})],
        "dance-party": [
            Mission("Salutul de final", "Dansatoarea face trei ture, apoi sare o singură dată pentru aplauze.",
                    "Folosește dansul cu Repetă 3. Lipește săritura la ieșirea din buclă.",
                    "Numeri trei Pop-uri și o singură săritură, la sfârșit.", {"broasca":[frog_dance]}),
            Mission("Duet în oglindă", "Adaugă un iepure în dreapta scenei, la opt pătrățele de broscuță. Se apropie și se depărtează de trei ori. Încheie cu o săritură împreună și un singur Pop.",
                    "Mută Pop după săritura broscuței. Ambii dansează pe același ritm. Dacă broscuța începe spre dreapta, în ce direcție începe partenerul?",
                    "Cei doi se apropie de trei ori, revin la locurile lor și sar împreună. Pop anunță sfârșitul.",
                    {"broasca":[frog_duet]},actors=((1,sj.actor("iepure","Rabbit",408,240,rabbit_dance,scale=.35,name="Iepure")),)),
            Mission("Solo la cererea publicului", "După duet, alege solistul atingându-l. Broscuța face o săritură mare, iepurele face două mici.",
                    "Pune câte un fir cu degetul galben la fiecare. Folosește Repetă 2 pentru săriturile mici.",
                    "De fiecare dată dansează doar personajul pe care îl atingi.",
                    {"broasca":[frog_duet,tap(hop(3))], "iepure":[rabbit_dance,tap(repeat(2,hop(1)))]}),
            Mission("Bis cu ecou", "Fă iepurele să răspundă la solo-ul broscuței. Întâi ea sare, apoi el răspunde cu cele două sărituri mici.",
                    "La capătul solo-ului broscuței pune Trimite portocaliu. La iepure, solo-ul poate porni când primește portocaliu.",
                    "O atingere pe broscuță dă o săritură mare și două mici, pe rând. De la steag rămâne duetul.",
                    {"broasca":[frog_duet,tap(hop(3),send("Orange"))],"iepure":[rabbit_dance,hears("Orange",repeat(2,hop(1)))]})],
        "meet-and-greet": [
            Mission("Amândoi ies în întâmpinare", "Cățelul face doi pași și salută. Când îl aude, iepurele vine doi pași spre el, sare de bucurie și răspunde.",
                    "Cățelul pornește la steag. La iepure pune drumul spre stânga imediat după plicul portocaliu.",
                    "Fiecare face doi pași spre celălalt. Iepurele se apropie abia după «Salut!».",
                    {"caine":[flag(forward(2),say("Salut!"),send("Orange"))], "iepure":[hears("Orange",back(2),hop(2),say("Bună!"))]}),
            Mission("Prima pasă", "Pune o minge pe iarbă, cu două pătrățele în stânga iepurelui, la lăbuțele lui când ajunge. Cățelul cere o pasă. Iepurele ajunge la minge, strigă «Prinde!» și o trimite la cățel.",
                    "Păstrează portocaliul pentru invitație. Din locul în care ajunge iepurele până la cățel sunt patru pătrățele. Pornește mingea cu albastru.",
                    "Mingea așteaptă la sol cât vorbesc cei doi. După «Prinde!» ajunge la lăbuțele cățelului.",
                    {"caine":[invite], "iepure":[pass_ball]}, actors=((1,sj.actor("minge","Ball",240,253,hears("Blue",back(4)),scale=.32,name="Minge")),)),
            Mission("Se aude prinderea", "Cei din ultima bancă vor să audă când cățelul prinde mingea. Adaugă un singur sunet chiar la sosire.",
                    "Selectează mingea. Lipește Pop după drumul de patru pași spre cățel.",
                    "Mingea traversează în liniște. Sunetul vine când atinge lăbuțele cățelului.", {"minge":[hears("Blue",back(4),pop())]}),
            Mission("Dă pasa înapoi", "Când mingea a ajuns la cățel, atinge-o. Trimite-o înapoi la iepure și fă Pop când o primește.",
                    "Adaugă mingii un fir cu degetul. Întoarcerea are aceeași lungime ca prima pasă.",
                    "Steagul trimite mingea la cățel. O singură atingere o aduce înapoi la iepure.",
                    {"minge":[hears("Blue",back(4),pop()),tap(forward(4),pop())]})],
        "conversation": [
            Mission("Ultimul cuvânt", "Dă-i iepurelui a patra replică, «La minge!». După ce o spune, sare de bucurie. Jucați întâi dialogul cu voce tare.",
                    "După «Hai!» cățelul trimite verde. Numai firul nou al iepurelui începe cu plicul verde.",
                    "Auzi colegii citind patru replici în ordinea cățel, iepure, cățel, iepure. Abia la final sare iepurele.",
                    {"caine":[flag(forward(4),say("Jucăm?"),send("Orange")),hears("Blue",say("Hai!"),send("Green"))],
                     "iepure":[hears("Orange",say("Da!"),send("Blue")),last_line]}),
            Mission("De la vorbe la joc", "După ultima replică și săritură, mută povestea în sala de sport. Acolo mingea de baschet face două driblinguri.",
                    "Adaugă pagina 2 cu sala și mingea la două pătrățele de podea. În parc, numai ultimul fir al iepurelui deschide pagina 2.",
                    "Se văd toate cele patru replici în parc. Sala apare după ele, iar mingea atinge podeaua exact de două ori.",
                    {"iepure":[hears("Orange",say("Da!"),send("Blue")),hears("Green",say("La minge!"),hop(1),b("gotopage",2))]},
                    pages=(new_page("Gym",gym_ball),)),
            Mission("Alege momentul aruncării", "În sală, după cele două driblinguri, mingea așteaptă copilul. La atingere, arunc-o două pătrățele în sus, fă Pop în vârf și prinde-o la aceeași înălțime.",
                    "Păstrează driblingurile la steag. Aruncarea primește un șir separat cu degetul galben.",
                    "Poți aștepta cât vrei. La atingere, mingea urcă, face Pop și revine la loc.",
                    {"baschet":[flag(repeat(2,*dribble)),tap(up(2),pop(),down(2))]}),
            Mission("Încă o partidă", "Pe pagina sălii adaugă un cățel pe margine. Când îl atingi, el te duce înapoi în parc pentru o nouă invitație.",
                    "La cățelul din sală leagă degetul galben de blocul roșu cu miniatura paginii 1.",
                    "Atingerea mingii comandă o aruncare. Atingerea cățelului reia dialogul și te aduce din nou în sală.",
                    {}, actors=((2,sj.actor("antrenor","Dog",360,252,tap(b("gotopage",1)),scale=.32,name="Cățelul din sală")),))]
    }
