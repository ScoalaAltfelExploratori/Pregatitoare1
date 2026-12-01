"""Build concise lesson plans followed by illustrated student references."""
from pathlib import Path
import json
import shutil
import tempfile
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from pypdf import PdfReader, PdfWriter

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / 'Plan_lectii_ScratchJr_60min.json').read_text(encoding='utf-8'))
PROGRESSION = {l['number']:l for l in json.loads((ROOT / 'Progresia_cursului.json').read_text(encoding='utf-8'))['lessons']}
OUT = ROOT.parent / 'output' / 'pdf' / 'Plan_lectii_ScratchJr_60min.pdf'
INK, TEAL, MUTED = map(colors.HexColor, ['#172d3e', '#087f75', '#52636f'])
for name, file in [('Body', 'arial.ttf'), ('Bold', 'arialbd.ttf')]:
    pdfmetrics.registerFont(TTFont(name, str(Path('C:/Windows/Fonts') / file)))
pdfmetrics.registerFontFamily('Body', normal='Body', bold='Bold', italic='Body', boldItalic='Bold')
styles = {
    'title': ParagraphStyle('title', fontName='Bold', fontSize=25, leading=28, textColor=INK, spaceAfter=5),
    'sub': ParagraphStyle('sub', fontName='Body', fontSize=11, leading=14, textColor=MUTED, spaceAfter=9),
    'body': ParagraphStyle('body', fontName='Body', fontSize=9.3, leading=12.2, textColor=INK, spaceAfter=6),
    'head': ParagraphStyle('head', fontName='Bold', fontSize=10, leading=13, textColor=TEAL, spaceBefore=6, spaceAfter=4),
    'cell': ParagraphStyle('cell', fontName='Body', fontSize=9.3, leading=12.2, textColor=INK),
    'small': ParagraphStyle('small', fontName='Body', fontSize=8.7, leading=11.4, textColor=MUTED, spaceAfter=4),
}
def p(text, style='body'): return Paragraph(text, styles[style])
def plan_story(lesson):
    story=[]
    assert sum(int(x['minutes'].split('-')[1])-int(x['minutes'].split('-')[0]) for x in lesson['schedule'])==60
    story += [p(escape(lesson['title']), 'title'), p(escape(lesson['subtitle']), 'sub'),
              p('<b>Obiectiv.</b> '+escape(lesson['goal'])), p('<b>Scena.</b> '+escape(lesson['setup']))]
    rows=[]
    for row in lesson['schedule']:
        rows.append([p('<b>'+escape(row['minutes'])+'</b><br/>min', 'cell'),p('<b>'+escape(row['title'])+'</b><br/>'+escape(row['text']), 'cell')])
    table=Table(rows, colWidths=[43, 484], hAlign='LEFT')
    table.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),('LINEBELOW',(0,0),(-1,-1),.35,colors.HexColor('#d9e2e8')),('BACKGROUND',(0,4),(-1,4),colors.HexColor('#eef5f4'))]))
    story += [Spacer(1,3),table,p('REPERE PENTRU PROFESOR', 'head')]
    for line in lesson['solutions']: story.append(p(escape(line)))
    story.append(p(escape(lesson['hint']), 'small'))
    story.append(p('DOUĂ PROVOCĂRI DE REZERVĂ', 'head'))
    for item in lesson['backups']: story.append(p('<b>'+escape(item['title'])+'</b> '+escape(item['text'])))
    story.append(p('<b>În parcursul cursului.</b> '+escape(PROGRESSION[lesson['number']]['pdf']), 'small'))
    story.append(p(escape(lesson['teacher_note']), 'small'))
    if lesson.get('student_reference'):
        story.append(p(escape(lesson['student_reference']), 'small'))
    return story

def decorate(c, doc, lesson, number):
    c.saveState();c.setFont('Bold',8);c.setFillColor(TEAL)
    c.drawString(34,A4[1]-29,f'SCRATCHJR / LECȚIA {lesson["number"]:02} / PLAN CONCIS')
    c.drawRightString(A4[0]-34,A4[1]-29,'60 MINUTE / 6-7 ANI')
    c.setStrokeColor(colors.HexColor('#d9e2e8'));c.line(34,31,A4[0]-34,31)
    c.setFont('Body',7.5);c.setFillColor(MUTED)
    c.drawString(34,19,lesson.get('footer','Biblioteca ScratchJr / Construim pe tabletă')+' / '+lesson.get('revision',DATA['revision']))
    c.drawRightString(A4[0]-34,19,str(number));c.restoreState()

OUT.parent.mkdir(parents=True,exist_ok=True)
TEMP=ROOT.parent/'tmp/pdfs/concise';TEMP.mkdir(parents=True,exist_ok=True)
from render_snapshot_guide import render_appendix as relay_appendix
from render_museum_guide import render_appendix as museum_appendix
from render_bus_guide import render_appendix as bus_appendix
from render_rehearsal_guide import render_appendix as rehearsal_appendix
from render_courier_guide import render_appendix as courier_appendix
from render_workshop_guide import render_appendix as workshop_appendix
from render_factory_guide import render_appendix as factory_appendix
from render_submarine_guide import render_appendix as submarine_appendix
from render_recycling_guide import render_appendix as recycling_appendix
from render_gardener_guide import render_appendix as gardener_appendix

def append_lesson(writer,lesson,start):
    num=lesson['number'];plan=TEMP/f'plan-{num}-{start}.pdf';appendix=TEMP/f'visual-{num}-{start}.pdf'
    decorate_page=lambda c,doc:decorate(c,doc,lesson,start)
    SimpleDocTemplate(str(plan),pagesize=A4,leftMargin=34,rightMargin=34,topMargin=45,bottomMargin=42,title=lesson['title'],author='Școala altfel').build(plan_story(lesson),onFirstPage=decorate_page,onLaterPages=decorate_page)
    reader=PdfReader(str(plan));assert len(reader.pages)==1,(num,len(reader.pages))
    writer.append(reader)
    render={1:relay_appendix,2:museum_appendix,3:bus_appendix,4:rehearsal_appendix,5:courier_appendix,6:workshop_appendix,7:factory_appendix,8:submarine_appendix,9:recycling_appendix,10:gardener_appendix}[num]
    outline=render(appendix,start+1)
    writer.append(PdfReader(str(appendix)))
    writer.add_outline_item(f'Lecția {num} - {lesson["title"]} - plan',start-1)
    for title,page in outline:writer.add_outline_item(title,page)

writer=PdfWriter()
for lesson in DATA['lessons']:append_lesson(writer,lesson,len(writer.pages)+1)
writer.add_metadata({'/Title':'ScratchJr - Planuri de 60 de minute și programe ilustrate','/Author':'Școala altfel'})
with OUT.open('wb') as stream:writer.write(stream)
assert len(PdfReader(str(OUT)).pages)==len(writer.pages)

def publish_pdf(source, destination):
    # Replace the completed export in one operation. An existing guide may be open for reading.
    with tempfile.NamedTemporaryFile(dir=destination.parent, suffix='.pdf', delete=False) as temp:
        staged = Path(temp.name)
    try:
        shutil.copyfile(source, staged)
        staged.replace(destination)
    finally:
        staged.unlink(missing_ok=True)

publish_pdf(OUT,ROOT/OUT.name)
for lesson in DATA['lessons']:
    single=PdfWriter();append_lesson(single,lesson,1)
    single.add_metadata({'/Title':f'Lecția {lesson["number"]} - {lesson["title"]} - Plan și programe ilustrate','/Author':'Școala altfel'})
    dest=OUT.parent/f'Ghid_profesor_Lectia_{lesson["number"]:02}.pdf'
    with dest.open('wb') as stream:single.write(stream)
    assert len(PdfReader(str(dest)).pages)==len(single.pages)
    publish_pdf(dest,ROOT/f'Lectia_{lesson["number"]:02}_ScratchJr'/dest.name)
print(f'Created course PDF ({len(writer.pages)} pages) and all {len(DATA["lessons"])} individual lesson PDFs.')
