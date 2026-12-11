# Lecția 5 – Robotul curier

**60 de minute · 7–8 ani · puzzle greu în bază · 10 minute de creație · două rezerve**

[Laboratorul fără cod](solutii_curier/start.sjr) · [Planul și programele ilustrate](Ghid_profesor_Lectia_05.pdf) · [Soluțiile pe etape](solutii_curier/README.md)

## Locul lecției în curs

**Reluăm:** Din ștafetă: transport sincronizat; din spectacol: operații care se termină înainte de continuare.

**Ce adăugăm:** Un ciclu de lucru complet: încărcare, transport, depunere și retur gol, apoi altă livrare.

**Verificăm înțelegerea:** Bateria și camera rămân în tăvile lor. Mario confirmă după întoarcerea curierului.

**Cum păstrăm ritmul:** Verificăm livrarea bateriei înainte să adăugăm camera. Urmărim pe rând comanda livrării și comanda transportului; sunt două niveluri de mesaje, nu două culori fără rol.

Pentru un fir deja înțeles: prinde-l de primul bloc și trage-l peste miniatura personajului destinatar din lista din stânga. Selectează destinatarul și verifică acea copie. Firele rămân independente; schimbă numai culoarea, distanța sau întârzierea cerută. Dacă firul dispare din greșeală, folosește Undo. [Reper oficial](https://sites.bc.edu/scratchjr/learn/).

[Progresia celor zece lecții](../Progresia_cursului.md).
## Povestea de spus copiilor

„Sonic și Mario au construit un rover la clubul de robotică. Mario îl pregătește pentru prima probă. Îi trebuie bateria ca să pornească motoarele și camera ca să urmărească linia de pe pistă. Sonic are ambele piese la magazie. Pe platforma curierului încape o singură piesă. Cum le ducem pe amândouă dintr-o singură comandă?”

Sonic pregătește piesele în stânga, iar Mario le așteaptă lângă rover, la bancul din dreapta. Cere-le copiilor să arate cele două piese, să recunoască simbolul fiecărei tăvi și să prezică unde trebuie să fie curierul înainte să ridice camera. La sfârșitul lecției, Mario are tot ce îi trebuie pentru probă.

## Pregătirea laboratorului · 0–8 minute

1. Înainte de oră, descarcă [starterul](solutii_curier/start.sjr) și deschide-l cu ScratchJr pe fiecare tabletă. În editorul din browser folosește Open din galerie. Toate imaginile sunt incluse. Soluțiile rămân la profesor.
2. Deschide proiectul „L05 Sonic și Mario - Laboratorul fără cod”. Copiii păstrează pozițiile din scenă și construiesc într-un singur proiect de la M1 până la M3. Pentru a adăuga blocuri, selectează miniatura personajului în stânga.
3. Înainte de fiecare probă apasă Stop dacă programul rulează, apoi Reset Characters (săgeata albastră de sus). Atinge-l **pe Sonic pe scenă**, la magazie. În starter, atingerea va produce primul efect abia după ce copiii construiesc M1.

## Cum explicăm plicurile

Arată întâi firul lui Sonic și firul galben al curierului. Un plic închis trimite comanda. Un plic deschis de aceeași culoare pornește un fir. Firul care trimite continuă după terminarea firelor pornite de mesaj. Acesta este motivul pentru care putem programa returul imediat după comanda de livrare. Introdu culorile pe măsură ce apar în misiuni.

| Plic | Ce pornește | Cine primește |
| --- | --- | --- |
| Galben | Comanda lui Sonic | Curierul |
| Portocaliu | Încărcarea și livrarea bateriei | Bateria |
| Albastru | Transportul bateriei pe platformă | Curierul și bateria |
| Verde | Încărcarea și livrarea camerei | Camera |
| Mov | Transportul camerei pe platformă | Curierul și camera |
| Roșu | Confirmarea la banc | Mario |

## Planul orei

| Minute | Ce construim |
| --- | --- |
| 0-8 | **Descoperim laboratorul.** Găsim roverul, piesele din magazie, platforma cu un loc și cele două tăvi de la banc. |
| 8-18 | **Bateria pe platformă.** O atingere pe Sonic încarcă bateria. Curierul stă la magazie până când piesa se așază pe platformă. |
| 18-32 | **Prima livrare.** Robotul și bateria parcurg împreună opt pătrățele. Bateria ajunge la fulger. Robotul revine gol. |
| 32-35 | **Pauză activă.** Un copil joacă rolul lui Sonic, altul mimează curierul. Clasa dă semnalul pentru fiecare retur gol. |
| 35-48 | **Roverul intră la probe · dificil, pentru toți.** Adăugăm camera după primul retur. Mario confirmă după a doua livrare și întoarcerea curierului. |
| 48-58 | **Creație · culoarul de service.** Așază bariera pe traseu. Alege și programează un ocol pe care să încapă robotul cu piesa și la dus, și la întors. |
| 58-60 | **Probă și salvare.** Resetăm și îl atingem pe Sonic. Copilul arată plicul care pornește a doua livrare. Salvăm în galerie. |

## Bateria pe platformă · 8–18 min

Sonic dă comanda. Bateria urcă pe platformă, iar robotul așteaptă la magazie.

Construiește cele trei fire scurte la Sonic, robot și baterie. Pornește o dată, apoi cere unui copil să indice locul unde stă camera.

**Indiciu.** Bateria pornește cu două coloane la stânga platformei și trei rânduri mai jos. Camera rămâne pe loc.

| Personaj | Program |
| --- | --- |
| Sonic • magazie | La atingere → Trimite galben |
| Mario • banc de probe | Fără program în această etapă. |
| Robot curier | Primește galben → Trimite portocaliu |
| Baterie | Primește portocaliu → Sus 3 → Dreapta 2 |
| Cameră | Fără program în această etapă. |
| Barieră de service | Fără program în această etapă. |

[Soluția editabilă pentru această etapă](solutii_curier/m1.sjr).

## Prima livrare · 18–32 min

Adaugă transportul până la banc. Mario confirmă primirea bateriei după ce curierul revine gol.

Păstrează M1. Extinde firul bateriei și pe cel al robotului. Adaugă firul albastru la ambele personaje și firul roșu la Mario. La probă, urmărește bateria în tavă cât timp robotul se întoarce.

**Indiciu.** Albastrul pornește aceleași opt mișcări la robot și la baterie. Descărcarea continuă după transport. Robotul așteaptă întreaga livrare înainte de retur.

| Personaj | Program |
| --- | --- |
| Sonic • magazie | La atingere → Trimite galben |
| Mario • banc de probe | Primește roșu → Spune Am bateria! |
| Robot curier | Primește galben → Trimite portocaliu → Stânga 8 → Trimite roșu |
| Robot curier | Primește albastru → Dreapta 8 |
| Baterie | Primește portocaliu → Sus 3 → Dreapta 2 → Trimite albastru → Dreapta 3 → Jos 3 |
| Baterie | Primește albastru → Dreapta 8 |
| Cameră | Fără program în această etapă. |
| Barieră de service | Fără program în această etapă. |

[Soluția editabilă pentru această etapă](solutii_curier/m2.sjr).

## Roverul intră la probe · 35–48 min · dificil

Puzzle greu. O singură atingere pe Sonic trebuie să livreze bateria și camera în tăvile lor. Mario dă undă verde după ambele retururi.

Păstrează M2. La cameră creează două fire, pentru încărcare și pentru transport. Adaugă firul mov la robot. Extinde itinerarul galben și schimbă replica lui Mario. Întreabă „Unde s-ar afla curierul dacă trimitem verde înainte de primul retur?”

**Indiciu.** Introdu verde după primul retur și mută roșu după al doilea. Înainte de probă, arată blocul la care camera are voie să plece.

| Personaj | Program |
| --- | --- |
| Sonic • magazie | La atingere → Trimite galben |
| Mario • banc de probe | Primește roșu → Spune Pot testa roverul! |
| Robot curier | Primește galben → Trimite portocaliu → Stânga 8 → Trimite verde → Stânga 8 → Trimite roșu |
| Robot curier | Primește albastru → Dreapta 8 |
| Robot curier | Primește mov → Dreapta 8 |
| Baterie | Primește portocaliu → Sus 3 → Dreapta 2 → Trimite albastru → Dreapta 3 → Jos 3 |
| Baterie | Primește albastru → Dreapta 8 |
| Cameră | Primește verde → Sus 3 → Dreapta 4 → Trimite mov → Dreapta 5 → Jos 3 |
| Cameră | Primește mov → Dreapta 8 |
| Barieră de service | Fără program în această etapă. |

[Soluția editabilă pentru această etapă](solutii_curier/m3.sjr).

## Culoarul de service · 48–58 min

O porțiune de podea este în lucru. Mută bariera în mijlocul traseului și alege pe unde trece curierul, inclusiv la întoarcere.

Pornește din M3. Mută bariera în culoar și fixează-i poziția de pornire. Copilul alege pe unde ocolește. În model, cele patru fire încărcate au același ocol, iar robotul îl parcurge invers la fiecare retur. Bariera este un reper vizual.

**Indiciu.** Modelul urcă trei rânduri, traversează opt coloane și coboară trei rânduri. Copiază ocolul la piesele transportate. La retur, numai robotul ocolește.

| Personaj | Program |
| --- | --- |
| Sonic • magazie | La atingere → Trimite galben |
| Mario • banc de probe | Primește roșu → Spune Pot testa roverul! |
| Robot curier | Primește galben → Trimite portocaliu → Sus 3 → Stânga 8 → Jos 3 → Trimite verde → Sus 3 → Stânga 8 → Jos 3 → Trimite roșu |
| Robot curier | Primește albastru → Sus 3 → Dreapta 8 → Jos 3 |
| Robot curier | Primește mov → Sus 3 → Dreapta 8 → Jos 3 |
| Baterie | Primește portocaliu → Sus 3 → Dreapta 2 → Trimite albastru → Dreapta 3 → Jos 3 |
| Baterie | Primește albastru → Sus 3 → Dreapta 8 → Jos 3 |
| Cameră | Primește verde → Sus 3 → Dreapta 4 → Trimite mov → Dreapta 5 → Jos 3 |
| Cameră | Primește mov → Sus 3 → Dreapta 8 → Jos 3 |
| Barieră de service | Fără program în această etapă. |

[Soluția editabilă pentru această etapă](solutii_curier/creatie.sjr).

## Bateria fragilă · Rezervă · +5 min

Sonic cere încărcare lentă pentru bateria de probă. După ce piesa s-a așezat, curierul poate circula normal.

Pornește din M3 pe traseul drept. Schimbă numai încărcarea bateriei. Urmărește primul pas al robotului și verifică dacă platforma poartă deja bateria.

**Indiciu.** Pune Viteză lentă înaintea ridicării și Viteză normală înainte de albastru. Verifică dacă bateria rămâne pe platformă la fiecare pas.

| Personaj | Program |
| --- | --- |
| Sonic • magazie | La atingere → Trimite galben |
| Mario • banc de probe | Primește roșu → Spune Pot testa roverul! |
| Robot curier | Primește galben → Trimite portocaliu → Stânga 8 → Trimite verde → Stânga 8 → Trimite roșu |
| Robot curier | Primește albastru → Dreapta 8 |
| Robot curier | Primește mov → Dreapta 8 |
| Baterie | Primește portocaliu → Viteză lentă → Sus 3 → Dreapta 2 → Viteză normală → Trimite albastru → Dreapta 3 → Jos 3 |
| Baterie | Primește albastru → Dreapta 8 |
| Cameră | Primește verde → Sus 3 → Dreapta 4 → Trimite mov → Dreapta 5 → Jos 3 |
| Cameră | Primește mov → Dreapta 8 |
| Barieră de service | Fără program în această etapă. |

[Soluția editabilă pentru această etapă](solutii_curier/r1.sjr).

## Camera are prioritate · Rezervă · +10 min

Mario vrea să regleze întâi unghiul camerei la banc. Livrați camera prima, apoi bateria pentru proba motoarelor.

Pornește din M3 pe traseul drept. Inversează verde și portocaliu în firul galben al robotului. Cere copilului să prezică ce tavă se umple prima și să explice când poate Mario porni proba.

**Indiciu.** Schimbă ordinea comenzilor verde și portocaliu la robot. Aceleași piese ajung în aceleași tăvi. Confirmarea rămâne după ultimul retur.

| Personaj | Program |
| --- | --- |
| Sonic • magazie | La atingere → Trimite galben |
| Mario • banc de probe | Primește roșu → Spune Pot testa roverul! |
| Robot curier | Primește galben → Trimite verde → Stânga 8 → Trimite portocaliu → Stânga 8 → Trimite roșu |
| Robot curier | Primește albastru → Dreapta 8 |
| Robot curier | Primește mov → Dreapta 8 |
| Baterie | Primește portocaliu → Sus 3 → Dreapta 2 → Trimite albastru → Dreapta 3 → Jos 3 |
| Baterie | Primește albastru → Dreapta 8 |
| Cameră | Primește verde → Sus 3 → Dreapta 4 → Trimite mov → Dreapta 5 → Jos 3 |
| Cameră | Primește mov → Dreapta 8 |
| Barieră de service | Fără program în această etapă. |

[Soluția editabilă pentru această etapă](solutii_curier/r2.sjr).

## Dacă un copil se blochează

- În editorul din browser, un bloc de mesaj poate apărea gol la primul import. Deschide săgeata de sub bloc și alege din nou culoarea din PDF. Plicul se va vedea.
- Atingerea nu are efect. Selectați-l pe Sonic din lista personajelor și verificați „La atingere → Trimite galben”. Selectați apoi curierul și găsiți „Primește galben”.
- Piesa alunecă de pe platformă. Comparați culoarea, viteza și distanța de transport la curier și la piesă. La descărcare se mișcă doar piesa.
- Camera pleacă prea devreme. În firul galben, primul „Stânga 8” aduce curierul în magazie înaintea plicului verde.
- La o nouă probă, piesele sunt încă la banc. Apăsați Reset Characters înainte de următoarea atingere pe Sonic.

În PDF, pagina 1 este planul și pagina 2 arată laboratorul. M1 și M2 sunt la paginile 3 și 4. Puzzle-ul greu este la 5–6, creația la 7–8, bateria fragilă la 9–10 și comanda urgentă la 11–12. În volumul cursului, lecția ocupă paginile 50–61.

[Probe în browser](verificare/Curierul_60min.md) · [Fișa de observație](Observatii_dupa_lectie.md)

[Autorii costumelor lui Sonic și Mario](resurse_curier/README.md).

## Materiale pentru oră

[Fișa copilului pe site](index.html) · [Fișa de împărțit copiilor, cu blocurile ilustrate](Fisa_elev_Lectia_05.pdf).

[Kenciby-on-fn (Sonic)](https://scratch.mit.edu/projects/604694919/) · [mightyguy11 (Mario)](https://scratch.mit.edu/projects/17082527/).

Arhiva lecției anterioare · [Ghid online vechi](ghid-profesor-50min.html) · [PDF vechi](Ghid_profesor_Lectia_05_50min.pdf) · [Cartonașe vechi](Cartonase_Lectia_05.pdf) · [Instrucțiuni vechi](README_50min.md) · [Pachet ZIP vechi](../Lectia_05_ScratchJr.zip).
