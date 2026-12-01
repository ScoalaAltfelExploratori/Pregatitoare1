"""Lesson 5 reference pages from the imported laboratory projects and their actual block captures."""
from pathlib import Path
import json
from PIL import Image
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from render_snapshot_guide import para

ROOT = Path(__file__).resolve().parent / 'Lectia_05_ScratchJr'
SHOTS = ROOT / 'capturi_laborator'
W, H = A4
TEAL = colors.HexColor('#14546a')
NAMES = {'onclick':'La atingere','onmessage':'Primește','message':'Trimite','up':'Sus','down':'Jos',
         'forward':'Dreapta','back':'Stânga','say':'Spune','setspeed':'Viteză'}
VALUES = {'Orange':'portocaliu','Blue':'albastru','Green':'verde','Purple':'mov','Yellow':'galben','Red':'roșu','null':''}
STORY = 'Sonic și Mario au construit un rover la clubul de robotică. Mario îl pregătește pentru prima probă. Îi trebuie bateria ca să pornească motoarele și camera ca să urmărească linia de pe pistă. Sonic are ambele piese la magazie. Pe platforma curierului încape o singură piesă. Cum le ducem pe amândouă dintr-o singură comandă?'
TASKS = {
    'm1': ('Bateria pe platformă', 'Sonic dă comanda. Bateria urcă pe platformă, iar robotul așteaptă la magazie.', 'Bateria pornește cu două coloane la stânga platformei și trei rânduri mai jos. Camera rămâne pe loc.'),
    'm2': ('Prima livrare', 'Adaugă transportul până la banc. Mario confirmă primirea bateriei după ce curierul revine gol.', 'Albastrul pornește aceleași opt mișcări la robot și la baterie. Descărcarea continuă după transport. Robotul așteaptă întreaga livrare înainte de retur.'),
    'm3': ('Roverul intră la probe', 'Puzzle greu. O singură atingere pe Sonic trebuie să livreze bateria și camera în tăvile lor. Mario dă undă verde după ambele retururi.', 'Introdu verde după primul retur și mută roșu după al doilea. Înainte de probă, arată blocul la care camera are voie să plece.'),
    'creatie': ('Culoarul de service', 'O porțiune de podea este în lucru. Mută bariera în mijlocul traseului și alege pe unde trece curierul, inclusiv la întoarcere.', 'Modelul urcă trei rânduri, traversează opt coloane și coboară trei rânduri. Copiază ocolul la piesele transportate. La retur, numai robotul ocolește.'),
    'r1': ('Bateria fragilă', 'Sonic cere încărcare lentă pentru bateria de probă. După ce piesa s-a așezat, curierul poate circula normal.', 'Pune Viteză lentă înaintea ridicării și Viteză normală înainte de albastru. Verifică dacă bateria rămâne pe platformă la fiecare pas.'),
    'r2': ('Camera are prioritate', 'Mario vrea să regleze întâi unghiul camerei la banc. Livrați camera prima, apoi bateria pentru proba motoarelor.', 'Schimbă ordinea comenzilor verde și portocaliu la robot. Aceleași piese ajung în aceleași tăvi. Confirmarea rămâne după ultimul retur.')}
TIMES = {'m1':'8–18 min','m2':'18–32 min','m3':'35–48 min · dificil','creatie':'48–58 min','r1':'Rezervă · +5 min','r2':'Rezervă · +10 min'}


def code(b):
    value = VALUES.get(b['value'], b['value'])
    if b['block']=='setspeed':
        value = {0:'lentă',1:'normală'}[int(value)]
    return (NAMES[b['block']]+' '+str(value)).strip()


def chain(s):
    return ' → '.join(code(b) for b in [s['trigger'],*s['actions']])


def picture(c, file, x, y, maxwidth, scale=1):
    path = SHOTS / file
    with Image.open(path) as im:
        w,h = im.size
    ratio = min(scale,maxwidth/w)
    c.drawImage(str(path),x,y-h*ratio,width=w*ratio,height=h*ratio)
    return y-h*ratio


def actor_program(c, key, a, x, y, width, scale=.68):
    y = para(c,a['name'],x,y,width,12,TEAL,True)-4
    if not a['scripts']:
        return para(c,'Fără program în această etapă.',x,y,width,10)-7
    for i,program in enumerate(a['scripts']):
        y = picture(c,f'{key}-{a["id"]}-{i}.jpg',x,y,width,scale)-3
        y = para(c,chain(program),x,y,width,9.3)-7
    return y


def render_appendix(dest,start_page=2):
    c=canvas.Canvas(str(dest),pagesize=A4)
    outline=[]
    number=start_page
    def begin(title,tag):
        outline.append((title,number-1))
        c.setFillColor(TEAL);c.setFont('Bold',8)
        c.drawString(34,H-28,'SCRATCHJR / LECȚIA 05 / LABORATORUL DE ROBOTICĂ')
        c.drawRightString(W-34,H-28,tag)
        c.setFont('Body',8);c.drawString(34,20,'ScratchJr Desktop Reborn · 1 decembrie 2026')
        c.drawRightString(W-34,20,str(number))
        return para(c,title,34,H-50,W-68,21,bold=True)-10
    y=begin('În laborator, înainte de prima comandă','0–8 min')
    y=para(c,STORY,34,y,W-68,12)-10
    y=picture(c,'start-scena.jpg',34,y,365)-12
    for title,body in [
        ('Pregătire', 'Importă proiectul de pornire pe fiecare tabletă înaintea orei. Sonic, Mario, curierul, bateria, camera și bariera sunt personaje selectabile. Starterul are toate imaginile și firele goale.'),
        ('Citește scena', 'Sonic lucrează la stânga. Mario așteaptă la dreapta. Arată platforma curierului și cele două tăvi de recepție. Fulgerul marchează bateria, cercul marchează obiectivul camerei.'),
        ('Probă', 'Selectează în stânga personajul căruia îi construiești firul. Pentru pornire apasă Stop dacă rulează, apoi Reset Characters și atinge-l pe Sonic în scenă. Așteaptă sfârșitul înainte de următoarea probă.')]:
        y=para(c,title,34,y,W-68,12,TEAL,True)-4
        y=para(c,body,34,y,W-68,11)-8
    y=para(c,'În browser, dacă un plic apare gol la import, deschide săgeata de sub bloc și alege din nou culoarea indicată pe pagina misiunii.',34,y,W-68,10)-14
    for label,url in [('Costumul lui Sonic de Kenciby-on-fn','https://scratch.mit.edu/projects/604694919/'),
                      ('Costumul lui Mario de mightyguy11','https://scratch.mit.edu/projects/17082527/')]:
        c.setFont('Body',9)
        c.setFillColor(TEAL)
        c.drawString(34,y,label)
        c.linkURL(url,(34,y-2,34+c.stringWidth(label,'Body',9),y+9))
        y-=13
    assert y>45
    c.showPage();number+=1
    manifest=json.loads((ROOT/'curier.json').read_text(encoding='utf-8'))
    for entry in manifest['projects']:
        key=entry['key']
        if key=='start':continue
        title,target,hint=TASKS[key]
        actors={a['id']:a for a in entry['pages'][0]['sprites']}
        separate=key not in ('m1','m2')
        y=begin(title,TIMES[key])
        y=para(c,target,34,y,W-68,12)-8
        if key in ('m2','m3','creatie'):
            bottom=picture(c,key+'-transport.jpg',34,y,153)
            picture(c,key+'-final.jpg',205,y,153)
            paragraph_end=para(c,hint,374,y,W-408,10.5)
            caption='Bateria pe platformă' if key=='m2' else 'Camera pe platformă'
            label_end=para(c,caption,34,bottom-3,153,9)
            para(c,'După returul gol',205,bottom-3,153,9)
            y=min(label_end,paragraph_end)-10
        else:
            bottom=picture(c,key+'-final.jpg',34,y,160)
            hint_end=para(c,hint,214,y,W-249,11)
            y=min(bottom,hint_end)-10
        y=min(actor_program(c,key,actors['mara'],34,y,247,.47),actor_program(c,key,actors['dan'],307,y,253,.47))-3
        y=actor_program(c,key,actors['robot'],34,y,W-68,.55 if key=='m2' else .65)
        if separate:
            y=para(c,'Continuă pe pagina următoare cu bateria și camera.',34,y,W-68,10)-5
            assert y>38,(key,y)
            c.showPage();number+=1
            y=begin(title+' / piesele',TIMES[key])
        y=actor_program(c,key,actors['baterie'],34,y,W-68,.50 if key=='m2' else .66)
        if separate:
            y=actor_program(c,key,actors['camera'],34,y,W-68)
        else:
            y=para(c,'Camera și bariera rămân pe loc. Ambele au spațiul de programare gol.',34,y,W-68,10)-8
        if separate:
            y=para(c,'Proba reușește când ambele piese rămân în tăvile marcate, robotul revine la Sonic și Mario spune „Pot testa roverul!”. Bariera rămâne fără cod.',34,y,W-68,10.5)-5
        assert y>38,(key,y)
        c.showPage();number+=1
    c.save()
    return outline
