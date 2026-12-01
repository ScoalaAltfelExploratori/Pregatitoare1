"""Build the seven editable projects for the rover test laboratory."""
import base64
import hashlib
import importlib.util
import io
import json
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
ART = ROOT / 'resurse_curier'
spec = importlib.util.spec_from_file_location('scratchjr_export', ROOT.parent / 'Lectia_00_ScratchJr/build_pack.py')
native = importlib.util.module_from_spec(spec)
spec.loader.exec_module(native)
native.ROOT = ROOT / 'solutii_curier'
block, script = native.b, native.script
TITLES = {'start':'Laboratorul fără cod', 'm1':'Bateria pe platformă', 'm2':'Prima livrare',
          'm3':'Roverul intră la probe', 'creatie':'Culoarul de service',
          'r1':'Bateria fragilă', 'r2':'Camera are prioritate'}


# Keep the actor IDs used by the projects and recordings; the displayed names and costumes
# can change without changing the message receivers. Positions and sizes are in stage pixels.
STATIONS = {
    'mara': ('sonic', 105, 121, 110, 152, 'Kenciby-on-fn', 'https://scratch.mit.edu/projects/604694919/'),
    'dan': ('mario', 381, 121, 91, 152, 'mightyguy11', 'https://scratch.mit.edu/projects/17082527/'),
}


def bitmap_svg(image, width, height, credit=''):
    buffer = io.BytesIO()
    if image.mode == 'RGBA':
        image.save(buffer, 'PNG', optimize=True)
        mime = 'image/png'
    else:
        image.save(buffer, 'JPEG', quality=93)
        mime = 'image/jpeg'
    encoded = base64.b64encode(buffer.getvalue()).decode('ascii')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
            f'<desc>{escape(credit)}</desc><g id="layer1"><image width="{width}" height="{height}" xlink:href="data:{mime};base64,{encoded}"/></g></svg>').encode()


def artwork():
    with Image.open(ART / 'laborator.jpg') as lab:
        floor = lab.copy()
        draw = ImageDraw.Draw(floor)
        # Painted receiving trays stay under the delivered parts; their symbols are
        # visible at the start so the destination can be predicted from the picture.
        for x, ink, symbol in [(408, '#91570e', 'battery'), (456, '#315377', 'camera')]:
            draw.rounded_rectangle((2*x-44,587,2*x+44,661), radius=13,
                                   outline=ink, fill='#dce6e6', width=4)
            if symbol=='battery':
                draw.polygon([(2*x+3,599),(2*x-12,626),(2*x-1,626),
                              (2*x-5,645),(2*x+13,617),(2*x+1,617)],fill=ink)
            else:
                draw.ellipse((2*x-16,606,2*x+16,638),outline=ink,width=4)
                draw.ellipse((2*x-8,614,2*x+8,630),fill=ink)
        assets = {'laborator': (480, 360, bitmap_svg(floor, 480, 360))}
    for actor_id, (file, _, _, width, height, author, url) in STATIONS.items():
        with Image.open(ART / (file + '.png')) as costume:
            svg = bitmap_svg(costume, width, height, f'{author} · {url}')
        assets[actor_id] = width, height, svg
    for key, width, height in [('robot',108,54),('baterie',40,32),('camera',40,32),('bariera',48,36)]:
        svg = (ART / (key + '.svg')).read_text(encoding='utf-8').encode('utf-8')
        assets[key] = width, height, svg
    return assets


def project(key, art):
    def actor(id, name, x, y, *scripts):
        width, height, svg = art[id]
        return dict(id=id, name=name, position=[x,y], size=[width,height], scale=1, shown=True,
                    asset=hashlib.md5(svg).hexdigest()+'.svg', scripts=[] if key=='start' else list(scripts))
    two = key not in ('m1','m2')
    go = [block('forward',8)]
    back = [block('back',8)]
    if key == 'creatie':
        go = [block('up',3), *go, block('down',3)]
        back = [block('up',3), *back, block('down',3)]
    order = ['Green','Orange'] if key=='r2' else ['Orange','Green']
    itinerary = [block('message',order[0])]
    if key != 'm1':
        itinerary += back
        if two:
            itinerary += [block('message',order[1]), *back]
        itinerary += [block('message','Red')]
    robot = [script('onmessage',*itinerary,color='Yellow')]
    if key != 'm1':
        robot.append(script('onmessage',*go,color='Blue'))
    if two:
        robot.append(script('onmessage',*go,color='Purple'))
    reply = 'Pot testa roverul!' if two else 'Am bateria!'
    dan = [] if key=='m1' else [script('onmessage',block('say',reply),color='Red')]
    actors = [actor('mara','Sonic • magazie',*STATIONS['mara'][1:3],script('onclick',block('message','Yellow'))),
              actor('dan','Mario • banc de probe',*STATIONS['dan'][1:3],*dan),
              actor('robot','Robot curier',144,276,*robot)]
    for id, name, x, load, carry, dx, drop in [
        ('baterie','Baterie',96,'Orange','Blue',2,3), ('camera','Cameră',48,'Green','Purple',4,5)]:
        cargo = []
        if id=='baterie' or two:
            loading = [block('up',3), block('forward',dx)]
            if key=='r1' and id=='baterie':
                loading = [block('setspeed',0),*loading,block('setspeed',1)]
            if key!='m1':
                loading += [block('message',carry),block('forward',drop),block('down',3)]
            cargo.append(script('onmessage',*loading,color=load))
            if key!='m1':
                cargo.append(script('onmessage',*go,color=carry))
        actors.append(actor(id,name,x,312,*cargo))
    actors.append(actor('bariera','Barieră de service',240,276 if key=='creatie' else 335))
    return [dict(background=hashlib.md5(art['laborator'][2]).hexdigest()+'.svg', focus='mara',sprites=actors,texts=[])]


def export(key, art):
    pages = project(key,art)
    title = 'L05 Sonic și Mario - '+TITLES[key]
    file = key+'.sjr'
    native.export(dict(name=title,short='Curier',path=file,pages=pages))
    path = native.ROOT / file
    with zipfile.ZipFile(path) as src:
        entries = {name:src.read(name) for name in src.namelist()}
    data = json.loads(entries['project/data.json'])
    for actor in pages[0]['sprites']:
        programs = data['json']['page1']['p1_'+actor['id']]['scripts']
        if len(programs)==3:
            for b in programs[2]:
                b[2]+=600
                b[3]-=95
    for name, (_, _, svg) in art.items():
        kind = 'backgrounds' if name=='laborator' else 'characters'
        entries[f'project/{kind}/{hashlib.md5(svg).hexdigest()}.svg'] = svg
    with Image.open(ART/'laborator.jpg') as lab:
        scene = lab.resize((480,360), Image.Resampling.LANCZOS)
    for costume_name, x, y, width, height, _, _ in STATIONS.values():
        with Image.open(ART / (costume_name + '.png')) as source:
            figure = source.resize((width, height), Image.Resampling.LANCZOS)
        scene.paste(figure, (x-width//2, y-height//2), figure)
    image = scene.resize((160,120), Image.Resampling.LANCZOS)
    buffer = io.BytesIO()
    image.save(buffer, 'PNG')
    thumb = buffer.getvalue()
    del entries['project/thumbnails/'+data['thumbnail']['md5']]
    data['thumbnail']['md5'] = hashlib.md5(thumb).hexdigest()+'.png'
    entries['project/thumbnails/'+data['thumbnail']['md5']] = thumb
    data['ctime']='2026-12-01 10:00:00'
    data['mtime']='1796119200000'
    entries['project/data.json'] = json.dumps(data,ensure_ascii=False).encode()
    with zipfile.ZipFile(path,'w') as dest:
        for name, content in entries.items():
            dest.writestr(zipfile.ZipInfo(name,(2026,12,1,10,0,0)),content,compress_type=zipfile.ZIP_DEFLATED)
    return dict(key=key,name=title,file=file,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),pages=pages)


if __name__=='__main__':
    art=artwork()
    manifest=dict(lesson=5,title='Robotul curier',duration=60,projects=[export(key,art) for key in TITLES])
    (ROOT/'curier.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
