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

    pickup = [forward(4), send("Orange")]
    to_school = [*pickup, forward(6), send("Blue")]
    board = hears("Orange", down(2), b("hide"))
    get_off = hears("Blue", forward(6), b("show"), up(3))
    enter_school = hears("Yellow", up(1), b("hide"))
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
            Mission("Ușile se deschid", "Când autobuzul oprește lângă copii, trimite un plic portocaliu. Ana și Dan se apropie și urcă.",
                    "La autobuz, pune plicul închis după săgeată. La fiecare copil, leagă plicul deschis de aceeași culoare de Jos 2 și Ascunde.",
                    "Apasă steagul. Copiii așteaptă pe trotuar până vine autobuzul? Îi vezi mergând spre el înainte să dispară?",
                    {"autobuz":[flag(*pickup)], "ana":[board], "dan":[board]}),
            Mission("Unde coborâm?", "Du autobuzul încă șase pătrățele, până la școală. Fă-i pe Ana și Dan să coboare acolo și să urce pe trotuar.",
                    "La sosire trimite plicul albastru. În șirul albastru al fiecărui copil pune Dreapta 6 cât e ascuns în autobuz, apoi Arată și Sus 3 până la intrare.",
                    "Uită-te întâi la stație, apoi la școală. Copiii apar din nou lângă autobuz abia când acesta oprește la școală?",
                    {"autobuz":[flag(*to_school)], "ana":[board,get_off], "dan":[board,get_off]}),
            Mission("Înapoi la garaj", "Copiii au coborât. Fă autobuzul să se întoarcă gol la locul de plecare cu o singură săgeată.",
                    "Câte pătrățele a mers în total? Pune săgeata spre stânga după plicul albastru.",
                    "Autobuzul a ajuns la garaj? Ana și Dan trebuie să rămână la școală.", {"autobuz":[flag(*to_school,back(10))]}),
            Mission("Sună de intrare", "Când copiii sunt în curtea școlii, atinge clădirea. Fă să sune soneria și cheamă-i pe amândoi înăuntru.",
                    "La școală leagă degetul galben de sunetul Pop și de un plic galben. La fiecare copil, pornește un șir nou pentru plicul galben.",
                    "După cursă, copiii așteaptă în curte. La atingerea școlii auzi soneria și îi vezi intrând.",
                    {"scoala":[tap(pop(),send("Yellow"))], "ana":[board,get_off,enter_school], "dan":[board,get_off,enter_school]})],
        "run-a-race": [
            Mission("Săritura de la sosire", "Mai dă o dată startul. De data asta cățelul aleargă repede și iepurele încet. Fiecare să sară de bucurie când ajunge.",
                    "La fiecare alergător lipește săritura după cei șase pași. Cine crezi că va sări primul?",
                    "Uită-te la iepure când sare cățelul. Mai are de alergat?", {"caine":[flag(speed(2),forward(6),hop(1))], "iepure":[flag(speed(0),forward(6),hop(1))]}),
            Mission("Câștigă cel care păstrează ritmul", "Cățelul pornește în fugă, dar obosește la jumătatea pistei. Iepurele își păstrează ritmul. Îl poți face să-l ajungă din urmă și să câștige?",
                    "La cățel încearcă trei pași cu viteza mare și trei cu viteza mică. La iepure încearcă viteza mijlocie pentru toți cei șase pași.",
                    "Cine conduce la jumătate? Cine sare primul la sosire?", {"caine":[race_dog], "iepure":[race_rabbit]}),
            Mission("Turul câștigătorului", "Cursa s-a terminat. Atinge câștigătorul și cheamă-l înapoi la start. Celălalt mai rămâne la linia de sosire.",
                    "La iepure începe un șir cu degetul galben. A venit șase pătrățele spre dreapta. Pe unde se întoarce?",
                    "Iepurele a ajuns la start? Verifică și unde a rămas cățelul.", {"iepure":[race_rabbit,tap(back(6))]}),
            Mission("Antrenament de frânare", "Cățelul mai vrea o încercare. Atinge-l la sosire. Fă-l să se retragă repede două pătrățele, apoi să se apropie încet de linie.",
                    "În noul șir al cățelului, alege viteza înainte de fiecare săgeată.",
                    "Arată linia cu degetul. Se oprește chiar acolo și a doua oară?",
                    {"caine":[race_dog,tap(speed(2),back(2),speed(0),forward(2))]})],
        "sunset": [
            Mission("Fotografia de la orizont", "Pregătește aparatul foto. Coboară soarele încet până la apă și ține-l acolo o secundă. Pop! Ai făcut poza. Acum poate să dispară.",
                    "La orizont, pune ceasul la 10. După ceas vin sunetul Pop și blocul Ascunde.",
                    "Mai vezi soarele cât numeri până la unu? Poza trebuie să se audă înainte să dispară.", {"soare":[flag(*sunset)]}),
            Mission("Noaptea dintre două fotografii", "S-a făcut noapte pe plajă. Lasă cerul fără soare două secunde. Apoi fă soarele să răsară, fără să mai apeși pe steag.",
                    "După Ascunde pune ceasul la 20. Folosește Arată ca soarele să se vadă iar. Cum îl duci sus?",
                    "Numără până la doi cât soarele e ascuns. De unde începe să urce?", {"soare":[flag(*sunset,wait(20),b("show"),up(2))]}),
            Mission("Fotografie la răsărit", "Ai deja poza de seară. Mai fă una dimineața, după primul pătrățel de urcare. Lasă apoi soarele să urce până sus.",
                    "În loc de o urcare de două pătrățele, încearcă două urcări de câte unu. Unde pui pauza și al doilea Pop?",
                    "La primul Pop soarele e la apă. La al doilea îl vezi puțin mai sus.",
                    {"soare":[flag(*sunset,wait(20),b("show"),up(1),wait(10),pop(),up(1))]}),
            Mission("Barca din fotografie", "Ce-ar fi să prinzi și o barcă în poză? Pune-o pe apă, cu patru pătrățele în stânga soarelui. Fă-o să plece când o atingi.",
                    "Barca are de mers patru pași spre dreapta. Pornește apusul și alege când atingi barca.",
                    "Uită-te la apă când auzi Pop. Ai prins barca sub soare? Mai încearcă o dată dacă a plecat prea târziu.",
                    {}, actors=((1,sj.actor("barca","Boat2",204,164,tap(forward(4)),scale=.18,name="Barcă")),))],
        "moonrise-after-sunset": [
            Mission("Două etape prin telescop", "Privește luna prin telescop. După două pătrățele fă-i o poză cu Pop. Ține luna pe loc o secundă, apoi las-o să mai urce două pătrățele.",
                    "Lucrează pe pagina 2. Pune sunetul și ceasul între cele două urcări.",
                    "Unde era luna când ai auzit Pop? Unde a ajuns după pauză?", {"luna":[flag(*moon_photo)]}),
            Mission("Albumul clasei", "Hai să ducem poza în clasă. Adaugă o a treia pagină cu sala de clasă și un cățel. Când luna a ajuns sus, treci în clasă. Cățelul spune «Am poza!».",
                    "Fă întâi pagina cu +. Apoi întoarce-te la lună. În grupa roșie ai acum și poza paginii 3.",
                    "Pornește de pe plajă și lasă tableta pe masă. Ajungi în clasă după ce ai văzut luna urcând?",
                    {"luna":[flag(*moon_photo,b("gotopage",3))]}, pages=(new_page("Classroom",sj.actor("fotograf","Dog",240,240,flag(say("Am poza!")),scale=.38,name="Fotograf")),)),
            Mission("Mai arată-ne o dată!", "Cățelul arată poza. Un coleg cere să mai vadă o dată apusul. Fă povestea să reînceapă când atinge cățelul.",
                    "Pe pagina 3, adaugă la cățel un șir cu degetul galben și blocul roșu care arată plaja.",
                    "Povestea te așteaptă în clasă. Atinge cățelul. Te întorci la album după încă un apus?",
                    {"fotograf":[flag(say("Am poza!")),tap(b("gotopage",1))]}),
            Mission("Album cu două cadre", "De data asta vrem două poze cu luna: una la jumătatea drumului și alta sus. Mai lasă o secundă pentru ultima poză. Ce va spune cățelul în clasă?",
                    "Al doilea Pop vine după ultima urcare. Mai ai de schimbat balonul de pe pagina 3.",
                    "Numără sunetele prin telescop. Se potrivește numărul lor cu ce spune cățelul?",
                    {"luna":[flag(*moon_photo,pop(),wait(10),b("gotopage",3))], "fotograf":[flag(say("Două poze!")),tap(b("gotopage",1))]})],
        "spooky-forest": [
            Mission("Curaj, broscuțo!", "Broscuța a auzit liliacul și s-a ascuns. Las-o să tragă cu ochiul după două secunde. Când atingi liliacul, trimite-l înapoi în copac.",
                    "La broscuță, după Ascunde, pune ceasul la 20 și apoi Arată. La liliac păstrează întoarcerea de la atingere.",
                    "Așteaptă fără să atingi nimic. Cine apare? Acum atinge liliacul și vezi unde zboară.",
                    {"liliac":[flag(forward(4)),tap(back(4))],"broasca":[flag(hop(2),b("hide"),wait(20),b("show"))]}),
            Mission("Semnalul că pădurea e liberă", "Liliacul pleacă să vadă dacă pădurea e liniștită. La capătul zborului așteaptă o secundă și se întoarce singur. Abia când ajunge acasă îi dă de veste broscuței că poate ieși.",
                    "Mută săgeata de întoarcere după pauza din șirul cu steag. La capăt pune Trimite portocaliu. Scoate ceasul broscuței. Fă-i un șir nou: când primește portocaliu, se arată și sare.",
                    "Urmărește copacul. Când iese broscuța, liliacul trebuie să fi ajuns deja acasă.", {"liliac":[patrol], "broasca":[flag(hop(2),b("hide")),frog_safe]}),
            Mission("De-a v-ați ascunselea", "Acum conduci tu jocul. După zbor, atinge broscuța ca să se ascundă. Când vrei să iasă, atinge liliacul.",
                    "Mai pune câte un șir cu degetul galben la fiecare. Broscuța știe să se ascundă, iar liliacul știe ce plic să trimită.",
                    "Ascunde broscuța și cheam-o afară de două ori. Ai putut alege de fiecare dată cât să stea ascunsă?", {"liliac":[patrol,tap(send("Orange"))],"broasca":[flag(hop(2),b("hide")),frog_safe,tap(b("hide"))]}),
            Mission("Încă un animal ascultă", "Pune și o pasăre pe o creangă. Când primește vestea de la liliac, pasărea sare și face Pop. Broscuța iese și ea.",
                    "Ce culoare așteaptă broscuța? Pune la pasăre un plic deschis de aceeași culoare.",
                    "Atinge broscuța, apoi liliacul. Vezi broscuța ieșind și pasărea sărind? Amândouă au primit același plic.",
                    {},actors=((1,sj.actor("pasare","Bird",342,144,hears("Orange",hop(1),pop()),scale=.33,name="Pasăre")),))],
        "dribble-a-basketball": [
            Mission("Fluierul de final", "Fă două driblinguri lente. Antrenorul dă semnalul cu Pop o singură dată, când mingea a urcat a doua oară.",
                    "Încearcă să arăți cu degetul unde se termină Repetă. De care parte pui sunetul ca să se audă doar la sfârșit?",
                    "Numără două lovituri de podea. Abia apoi se aude Pop.", {"minge":[flag(speed(0),repeat(2,*dribble),pop())]}),
            Mission("Driblează în mers", "Hai să înaintăm cu mingea. Fă trei driblinguri. După fiecare, mergi cu un pătrățel spre dreapta. Păstrează semnalul de final.",
                    "În Repetă 3 ai deja Jos și Sus. Pune și pasul spre dreapta între brațele blocului, după Sus.",
                    "Arată cele trei locuri în care mingea atinge podeaua. Cât de departe a ajuns?",
                    {"minge":[travelling_ball]}),
            Mission("Drumul de întoarcere", "După semnal, atinge mingea. Adu-o înapoi la tine tot din trei driblinguri.",
                    "Începe alt șir cu degetul galben. Uită-te la drumul de dus. Ce săgeată trebuie să întorci?",
                    "Dă startul, apoi atinge mingea la capăt. Numără driblingurile la dus și la întors. Mingea e iar la locul ei?",
                    {"minge":[travelling_ball,tap(repeat(3,*dribble,back(1)))]}),
            Mission("Ascultă podeaua", "Roagă un coleg să închidă ochii. Poți face să audă fiecare lovitură de podea de la dus și să ghicească numărul driblingurilor?",
                    "Mută Pop înăuntrul blocului Repetă. În ce moment e mingea jos?",
                    "Colegul ar trebui să audă trei sunete. La întoarcere, driblingurile rămân tăcute.",
                    {"minge":[flag(repeat(3,down(2),pop(),up(2),forward(1))),tap(repeat(3,*dribble,back(1)))]})],
        "dance-party": [
            Mission("Salutul de final", "Publicul aplaudă. După a treia tură, fă broscuța să salute printr-o singură săritură.",
                    "Pune săritura după blocul Repetă 3. Urmărește cu degetul până unde ajung brațele lui.",
                    "Auzi trei Pop-uri. De câte ori sare broscuța?", {"broasca":[frog_dance]}),
            Mission("Duet în oglindă", "Adu-i broscuței un partener. Pune iepurele cu opt pătrățele mai la dreapta. Fă-i să se apropie și să se depărteze de trei ori, ca într-o oglindă. La final sar împreună și se aude un Pop.",
                    "Când broscuța face dreapta, ce pas face iepurele? Pune steag la amândoi și mută Pop după săritura broscuței.",
                    "Urmărește locul dintre ei cum se micșorează și crește. Sar în același timp?",
                    {"broasca":[frog_duet]},actors=((1,sj.actor("iepure","Rabbit",408,240,rabbit_dance,scale=.35,name="Iepure")),)),
            Mission("Solo la cererea publicului", "Pe cine vrei să mai vezi dansând? După duet, atinge broscuța pentru o săritură mare sau iepurele pentru două sărituri mici.",
                    "Fiecare are nevoie de un șir cu degetul galben. La iepure încape o săritură mică în Repetă 2.",
                    "Alege întâi iepurele, apoi broscuța. Dansează doar cel pe care l-ai chemat?",
                    {"broasca":[frog_duet,tap(hop(3))], "iepure":[rabbit_dance,tap(repeat(2,hop(1)))]}),
            Mission("Bis cu ecou", "La bis, iepurele îi răspunde broscuței. Tu o atingi doar pe ea. După săritura ei mare urmează cele două sărituri mici ale lui.",
                    "Broscuța trimite portocaliu când a terminat de sărit. La iepure înlocuiește degetul galben cu plicul deschis portocaliu.",
                    "Ține mâinile sus după prima atingere. Iepurele își așteaptă rândul și intră singur?",
                    {"broasca":[frog_duet,tap(hop(3),send("Orange"))],"iepure":[rabbit_dance,hears("Orange",repeat(2,hop(1)))]})],
        "meet-and-greet": [
            Mission("Amândoi ies în întâmpinare", "Cei doi prieteni ies unul în întâmpinarea celuilalt. Cățelul face doi pași și salută. Iepurele vine și el doi pași spre cățel, sare și spune «Bună!».",
                    "La iepure pune săgeata spre stânga chiar după plicul deschis. Lasă săritura și balonul după săgeată.",
                    "Când cățelul spune «Salut!», iepurele e încă pe loc. Îl vezi venind după salut?",
                    {"caine":[flag(forward(2),say("Salut!"),send("Orange"))], "iepure":[hears("Orange",back(2),hop(2),say("Bună!"))]}),
            Mission("Prima pasă", "Pune mingea pe iarbă, cu două pătrățele în stânga iepurelui. Cățelul se apropie și întreabă «Pasezi?». Iepurele vine la minge, spune «Prinde!» și îi dă pasa.",
                    "Păstrează portocaliul pentru invitație. După «Prinde!», trimite albastru. Mingea așteaptă acest plic și are de mers patru pași spre stânga.",
                    "Unde e mingea cât timp cățelul cere pasa? După «Prinde!» trebuie să ajungă la lăbuțele lui.",
                    {"caine":[invite], "iepure":[pass_ball]}, actors=((1,sj.actor("minge","Ball",240,253,hears("Blue",back(4)),scale=.32,name="Minge")),)),
            Mission("Se aude prinderea", "Cum le dăm de știre și celor din ultima bancă că a ajuns mingea? Pune un Pop chiar când o prinde cățelul.",
                    "Alege mingea din stânga. Pune Pop după cei patru pași ai pasei.",
                    "Ascultă. Se aude mingea la plecare sau când ajunge la cățel?", {"minge":[hears("Blue",back(4),pop())]}),
            Mission("Dă pasa înapoi", "Acum iepurele așteaptă pasa înapoi. Atinge mingea când e la cățel și trimite-o la iepure. Las-o să facă Pop când ajunge.",
                    "Mai fă la minge un șir cu degetul galben. Drumul de întoarcere are tot patru pătrățele.",
                    "Pornește cu steagul, apoi dă pasa înapoi cu degetul. La cine a rămas mingea?",
                    {"minge":[hears("Blue",back(4),pop()),tap(forward(4),pop())]})],
        "conversation": [
            Mission("Ultimul cuvânt", "Iepurele ar vrea să aleagă jocul. După «Hai!», lasă-l să spună «La minge!» și să sară de bucurie. Spuneți întâi replicile voi doi.",
                    "După «Hai!», cățelul trimite verde. Pune la iepure un șir care începe cu plicul deschis verde.",
                    "Citiți pe rând cele patru baloane. Cine are ultima replică? Sare după ce a vorbit?",
                    {"caine":[flag(forward(4),say("Jucăm?"),send("Orange")),hears("Blue",say("Hai!"),send("Green"))],
                     "iepure":[hears("Orange",say("Da!"),send("Blue")),last_line]}),
            Mission("De la vorbe la joc", "Prietenii s-au înțeles. Hai cu ei în sala de sport! După ultima replică și săritura iepurelui, deschide pagina cu sala. Acolo mingea face două driblinguri.",
                    "Adaugă pagina 2 și pune mingea de baschet la două pătrățele de podea. Cine vorbește ultimul în parc? La capătul șirului lui vine blocul roșu cu pagina 2.",
                    "Apasă steagul în parc. Ai avut timp să citești toate replicile înainte de primul dribling?",
                    {"iepure":[hears("Orange",say("Da!"),send("Blue")),hears("Green",say("La minge!"),hop(1),b("gotopage",2))]},
                    pages=(new_page("Gym",gym_ball),)),
            Mission("Alege momentul aruncării", "După cele două driblinguri, tu alegi când arunci. Atinge mingea ca să urce două pătrățele. Pune un Pop sus, apoi adu-o jos, la mâna ta.",
                    "Lasă driblingurile în șirul cu steag. Începe aruncarea într-un șir nou, cu degetul galben.",
                    "Lasă mingea să te aștepte puțin. Când o atingi, face o singură aruncare?",
                    {"baschet":[flag(repeat(2,*dribble)),tap(up(2),pop(),down(2))]}),
            Mission("Încă o partidă", "Mai jucăm o dată? Pune un cățel pe marginea sălii. Când îl atingi, du-ne înapoi în parc, unde cei doi prieteni se invită la joacă.",
                    "Lucrează la cățelul de pe pagina 2. După degetul galben pune blocul roșu cu poza parcului.",
                    "În sală, încearcă pe rând mingea și cățelul. Pe care îl atingi ca să înceapă din nou conversația din parc?",
                    {}, actors=((2,sj.actor("antrenor","Dog",360,252,tap(b("gotopage",1)),scale=.32,name="Cățelul din sală")),))]
    }
