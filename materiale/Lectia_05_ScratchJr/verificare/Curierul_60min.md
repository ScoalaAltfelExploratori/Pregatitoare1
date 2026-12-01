# Robotul curier · verificarea laboratorului

Pe 1 decembrie 2026 am importat separat cele șapte proiecte „L05 Sonic și Mario”, cu Sonic și Mario, în ScratchJr Desktop Reborn, folosind Open din galerie. Am deschis fiecare proiect, am selectat personajele în editor pentru capturi, apoi am apăsat pe Sonic în scenă. Am înregistrat pozițiile afișate, starea programului și apariția replicii lui Mario.

| Proiect | Ce s-a văzut în browser | Captură |
| --- | --- | --- |
| Starter | Scenă cu șase personaje selectabile și programe goale. | [Start](../capturi_laborator/start-scena.jpg) |
| M1 | Bateria urcă pe platforma curierului staționat. Camera rămâne la magazie. | [Final M1](../capturi_laborator/m1-final.jpg) |
| M2 | Bateria călătorește cu robotul și rămâne la fulger. După retur, Mario spune „Am bateria!”. | [Final M2](../capturi_laborator/m2-final.jpg) |
| M3 | Bateria și camera sunt încărcate pe rând. Mario confirmă după al doilea retur. | [Final M3](../capturi_laborator/m3-final.jpg) |
| Creație | Robotul trece pe deasupra barierei încărcat și gol. Ambele piese ajung în tăvi. | [Traseul](../capturi_laborator/creatie-robot-0.jpg) |
| R1 | Încărcarea lentă a bateriei durează aproximativ două secunde până la plecare, față de una în M3. Transportul rămâne sincronizat. | [Firul bateriei](../capturi_laborator/r1-baterie-0.jpg) |
| R2 | Camera ajunge prima în tava cu obiectiv. Bateria este ridicată după retur. | [Comenzile inversate](../capturi_laborator/r2-robot-0.jpg) |

[Rularea în browser](capture_lab.cjs) selectează culorile existente din meniurile blocurilor pentru ca plicurile să apară și în capturile de la primul import. [Verificatorul](check_curier.py) compară amprentele proiectelor cu cele ale versiunilor importate și verifică pozițiile pe parcurs, ordinea, răspunsul final și distanța față de barieră. [Observații M3](../capturi_laborator/m3.json). [PDF cu programele tuturor etapelor](../Ghid_profesor_Lectia_05.pdf).

Mediul probei a fost [ScratchJr Desktop Reborn](https://richiesamlie.github.io/ScratchJr-Desktop-Reborn/app/home.html) în Chrome pe PC. Importul pe tableta Lenovo și ritmul unei ore cu elevii rămân de probat la clasă.

## Importul imaginilor PNG

Într-un proiect nou, am adăugat laboratorul prin galeria de decoruri. Prin galeria de personaje am adăugat pe rând Sonic, Mario, robotul, bateria, camera și bariera. Toate cele șapte miniaturi au apărut la import. Am comparat imaginile de pe scenă cu PNG-urile descărcabile, inclusiv transparența, apoi am revenit în galeria proiectelor și am redeschis proiectul salvat. Toate cele șapte imagini s-au păstrat. [Imaginile testate](../../../scratchjr/resurse/lectia-05-png/index.html)
