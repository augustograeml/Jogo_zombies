#!/usr/bin/env python3
"""Empacota SVGs em visualizador offline, PDF vetorial e ZIP de entrega.

Requer reportlab, svglib e pypdf. Os SVGs devem ser renderizados antes.
"""
from pathlib import Path
import html
import json
import math
import re
import subprocess
import xml.etree.ElementTree as ET
import zipfile

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, A3, landscape
from reportlab.lib.colors import HexColor, white
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics import renderPDF
from svglib.svglib import svg2rlg
from pypdf import PdfReader

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
PDF=ROOT/'output'/'pdf'/'uml-projeto-zombies.pdf'
PDF.parent.mkdir(parents=True,exist_ok=True)
MODEL=json.loads((OUT/'modelo-uml.json').read_text())
DIAGRAMS=json.loads((OUT/'diagramas.json').read_text())
SVG={d['id']:(OUT/'svg'/f"{d['id']}.svg").read_text() for d in DIAGRAMS}
for id,value in SVG.items():
    ET.fromstring(value)
    if any(s in value for s in ['Syntax Error','java.lang.','An error has occured','You should send a mail']):
        raise ValueError(f'SVG com erro de renderizacao: {id}')

# Contadores calculados do modelo, para o visualizador e o PDF nao defasarem.
_headers=sum(f['path'].endswith('.h') for f in MODEL['files'])
_sources=sum(f['path'].endswith('.cpp') for f in MODEL['files'])
_production=[t for t in MODEL['types'].values() if t['kind']!='module' and not t['local']]
COUNTS={'files':len(MODEL['files']),'headers':_headers,'sources':_sources,
        'classes':sum(t['kind']=='class' for t in _production),
        'structs':sum(t['kind']=='struct' for t in _production),
        'enums':sum(t['kind']=='enum' for t in _production),
        'modules':sum(t['kind']=='module' for t in MODEL['types'].values()),
        'locals':sum(bool(t['local']) for t in MODEL['types'].values()),
        'diagrams':len(DIAGRAMS)}
def revision_date():
    """Data do commit da revisao analisada (dd/mm/aaaa); vazio se o Git nao estiver disponivel."""
    try:
        iso=subprocess.check_output(['git','show','-s','--format=%cs',MODEL['revision']],cwd=ROOT,text=True,stderr=subprocess.DEVNULL).strip()
    except (OSError,subprocess.CalledProcessError):
        return ''
    return f'{iso[8:10]}/{iso[5:7]}/{iso[0:4]}' if re.fullmatch(r'\d{4}-\d{2}-\d{2}',iso) else ''
REVISION_DATE=revision_date()
REVISION_LABEL='revisão '+MODEL['revision'][:8]+(f' (commit de {REVISION_DATE})' if REVISION_DATE else '')
SUMMARY=(f"{COUNTS['files']} arquivos próprios · {COUNTS['classes']} classes · {COUNTS['structs']} structs · "
         f"{COUNTS['enums']} enums · {COUNTS['diagrams']} diagramas")
NUMBERS={0:'zero',1:'um',2:'dois',3:'três',4:'quatro',5:'cinco',6:'seis',7:'sete',8:'oito',9:'nove',10:'dez'}
def spelled(n):
    return NUMBERS.get(n,str(n)).capitalize()

PAGE=r'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>UML completo | Zombies++</title>
<style>
:root{color-scheme:light;--ink:#223247;--muted:#5d6d80;--line:#d8e0e9;--accent:#355e4a;--paper:#fff;--wash:#f4f7fa}
*{box-sizing:border-box}body{margin:0;background:var(--wash);color:var(--ink);font:15px/1.5 system-ui,sans-serif}
button,input,select{font:inherit}button,a{touch-action:manipulation}button{cursor:pointer;border:1px solid var(--line);border-radius:6px;background:white;color:var(--ink);padding:7px 12px}button:hover{background:#edf2f7}button:focus-visible,a:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #7194c0;outline-offset:2px}
a{color:var(--accent)}header{background:var(--paper);padding:22px 26px 18px;border-bottom:1px solid var(--line)}header h1{margin:0 0 3px;font-size:26px;letter-spacing:-.5px}header p{margin:0;color:var(--muted)}.topline{display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap}.links{display:flex;gap:18px;flex-wrap:wrap;font-size:14px}.tabs{display:flex;gap:6px;margin-top:17px}.tabs button[aria-selected=true]{background:var(--ink);color:white;border-color:var(--ink)}
main{padding:18px 24px;display:grid;grid-template-columns:270px minmax(0,1fr);gap:22px}aside{min-width:0}aside label{display:block;font-size:13px;color:var(--muted);margin-bottom:5px}input{width:100%;padding:8px 10px;border:1px solid var(--line);border-radius:5px;background:white;color:var(--ink)}#navigation{margin-top:12px;max-height:72vh;overflow:auto}#navigation button{display:block;text-align:left;width:100%;border:0;background:transparent;margin-bottom:3px;padding:8px 9px;font-size:13px;border-left:3px solid transparent;border-radius:0}#navigation button[aria-current=true]{background:#e8efe9;border-left-color:var(--accent);font-weight:600}#navigation small{display:block;color:var(--muted);font-size:11px}
.viewer{min-width:0}h2{margin:0;font-size:20px}#description{margin:5px 0 10px;color:var(--muted);font-size:14px}.tools{display:flex;align-items:center;gap:7px;flex-wrap:wrap;margin-bottom:10px}.tools button{min-width:40px}.tools output{font-variant-numeric:tabular-nums;min-width:58px;text-align:center;font-size:13px}.tools a{font-size:13px;margin-left:5px}.hint{font-size:12px;color:var(--muted);margin:8px 0}#viewport{overflow:auto;background:white;border:1px solid var(--line);height:72vh;min-height:400px;max-height:1100px;position:relative}#drawing{padding:22px;box-sizing:content-box}#drawing svg{display:block;width:100%;height:100%;max-width:none}#sources{font-size:12px;margin-top:8px;color:var(--muted);overflow-wrap:anywhere}
#catalog{padding:22px 26px}#catalog h2{margin-bottom:7px}.catalog-layout{display:grid;grid-template-columns:350px minmax(0,1fr);gap:24px;margin-top:14px}.type-list{max-height:72vh;overflow:auto}.type-list button{display:block;width:100%;text-align:left;font-size:12px;margin-top:4px;overflow-wrap:anywhere}.type-list button[aria-current=true]{background:#e8efe9;border-color:var(--accent)}.source{font-size:13px;color:var(--muted)}.members{border-collapse:collapse;width:100%;margin:12px 0;font-size:13px}.members th,.members td{text-align:left;border-bottom:1px solid var(--line);padding:8px;vertical-align:top;overflow-wrap:anywhere}.members th{font-weight:600}.members code{font-size:12px;white-space:pre-wrap}.panel{min-width:0}.panel h3{font-size:16px;margin:20px 0 5px}.panel pre{white-space:pre-wrap;overflow-wrap:anywhere;font:12px/1.7 ui-monospace,monospace}.note{padding:12px 0;color:var(--muted);font-size:13px}.hidden,[hidden]{display:none!important}footer{padding:15px 26px;color:var(--muted);font-size:12px;border-top:1px solid var(--line)}
@media(max-width:900px){main{grid-template-columns:1fr;padding:15px}.catalog-layout{grid-template-columns:1fr}#navigation{max-height:200px;display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}.type-list{max-height:240px}#viewport{height:65vh}.links{gap:12px}}@media(max-width:480px){header{padding:16px}#catalog{padding:16px}#navigation{grid-template-columns:1fr}h1{font-size:23px!important}.tools a{margin:0}#viewport{min-height:360px}.members th,.members td{padding:6px}}
@media print{header .tabs,aside,.tools,.links,.hint,footer{display:none}main{display:block;padding:0}#viewport{height:auto;overflow:visible;border:0}#drawing{width:100%!important;height:auto!important;padding:0}}
</style>
</head>
<body>
<header><div class="topline"><div><h1>Zombies++ · UML completo</h1><p>__SUMMARY__</p></div><div class="links"><a href="../../output/pdf/uml-projeto-zombies.pdf">PDF completo</a><a href="zombies-projeto.mdj" download>StarUML editável</a><a href="uml-zombies-completo.zip" download>Baixar pacote</a><a href="README.md">Análise e legenda</a></div></div>
<div class="tabs" role="tablist" aria-label="Conteúdo"><button id="tab-diagrams" role="tab" aria-selected="true" aria-controls="diagrams" type="button">Diagramas</button><button id="tab-catalog" role="tab" aria-selected="false" aria-controls="catalog" type="button">Catálogo de tipos</button></div></header>
<main id="diagrams" role="tabpanel" aria-labelledby="tab-diagrams"><aside><label for="diagram-search">Encontrar um diagrama</label><input id="diagram-search" type="search" placeholder="Ex.: persistência, fases, IA"><nav id="navigation" aria-label="Vistas UML"></nav></aside><section class="viewer"><h2 id="diagram-title"></h2><p id="description"></p><div class="tools"><button id="zoom-out" type="button" aria-label="Diminuir zoom">−</button><output id="zoom-label" aria-live="polite"></output><button id="zoom-in" type="button" aria-label="Aumentar zoom">+</button><button id="fit" type="button">Ajustar à tela</button><button id="actual" type="button">100%</button><a id="svg-link" download>SVG</a><a id="source-link" download>PlantUML editável</a></div><div id="viewport" aria-label="Diagrama; use as barras de rolagem para navegar"><div id="drawing"></div></div><p class="hint">A prancha 15 reúne todos os membros. As vistas 02–14 detalham cada parte. Amplie e role para ler diagramas extensos; Ctrl + roda ajusta o zoom.</p><p id="sources"></p></section></main>
<section id="catalog" role="tabpanel" aria-labelledby="tab-catalog" hidden><h2>Tipos, membros e origem</h2><p class="note">Nomes reais, com namespace completo. Os __MODULES__ agrupamentos «module» representam funções livres; não são classes C++. __LOCALS__ structs «local» são auxiliares de implementação.</p><div class="catalog-layout"><div><label for="type-search">Buscar classe, struct, enum ou módulo</label><input id="type-search" type="search" placeholder="Ex.: Jogador, Mundo, Repositorio"><div id="type-list" class="type-list"></div></div><article id="type-detail" class="panel" aria-live="polite"></article></div></section>
<footer>Código analisado: __REVISION__ · defaults omitidos nas vistas de classes · SFML e nlohmann::json representados como dependências externas.</footer>
<script>
'use strict';
const diagrams=__DIAGRAMS__;
const svgs=__SVGS__;
const model=__MODEL__;
const $=id=>document.getElementById(id);
const esc=value=>String(value).replace(/[&<>"']/g,ch=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
const normalize=value=>String(value).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
let current='02-personagens',scale=1,baseWidth=1,baseHeight=1;
function navigation(){const term=normalize($('diagram-search').value);$('navigation').innerHTML=diagrams.filter(d=>normalize(d.title+' '+d.description).includes(term)).map(d=>`<button type="button" data-diagram="${d.id}" aria-current="${d.id===current}">${esc(d.title)}<small>${esc(d.kind)}</small></button>`).join('');}
function zoom(value,center=true){const viewport=$('viewport'),cx=viewport.scrollLeft+viewport.clientWidth/2,cy=viewport.scrollTop+viewport.clientHeight/2,old=scale;scale=Math.max(.06,Math.min(3,value));$('drawing').style.width=(baseWidth*scale)+'px';$('drawing').style.height=(baseHeight*scale)+'px';$('zoom-label').value=Math.round(scale*100)+'%';if(center){viewport.scrollLeft=cx*scale/old-viewport.clientWidth/2;viewport.scrollTop=cy*scale/old-viewport.clientHeight/2;}}
function showDiagram(id){current=id;const d=diagrams.find(x=>x.id===id);$('diagram-title').textContent=d.title;$('description').textContent=d.description;$('drawing').innerHTML=svgs[id];const svg=$('drawing').querySelector('svg');const vb=svg.viewBox.baseVal;baseWidth=vb.width;baseHeight=vb.height;svg.setAttribute('role','img');svg.setAttribute('aria-label',d.title);svg.style.width='100%';svg.style.height='100%';$('svg-link').href='svg/'+id+'.svg';$('source-link').href='plantuml/'+id+'.puml';const sources=d.sources||[...new Set(d.types.map(q=>model.types[q].source))];$('sources').textContent='Origem: '+sources.join(' · ');scale=1;zoom(id==='02-personagens'?.8:Math.min(1,($('viewport').clientWidth-48)/baseWidth),false);$('viewport').scrollTo(0,0);if(id==='02-personagens'){const focus=svg.querySelector('[data-entity="Ente"] rect');if(focus){$('viewport').scrollLeft=(Number(focus.getAttribute('x'))+Number(focus.getAttribute('width'))/2)*scale+22-$('viewport').clientWidth/2;}}navigation();}
$('navigation').addEventListener('click',e=>{const b=e.target.closest('[data-diagram]');if(b)showDiagram(b.dataset.diagram);});$('diagram-search').addEventListener('input',navigation);$('zoom-out').onclick=()=>zoom(scale/1.25);$('zoom-in').onclick=()=>zoom(scale*1.25);$('actual').onclick=()=>zoom(1);$('fit').onclick=()=>{zoom(Math.min(($('viewport').clientWidth-48)/baseWidth,($('viewport').clientHeight-48)/baseHeight),false);$('viewport').scrollTo(0,0);};$('viewport').addEventListener('wheel',e=>{if(e.ctrlKey){e.preventDefault();zoom(scale*(e.deltaY<0?1.12:1/1.12));}},{passive:false});
function tab(name){const catalog=name==='catalog';$('catalog').hidden=!catalog;$('diagrams').hidden=catalog;$('tab-catalog').setAttribute('aria-selected',catalog);$('tab-diagrams').setAttribute('aria-selected',!catalog);}
$('tab-diagrams').onclick=()=>tab('diagrams');$('tab-catalog').onclick=()=>tab('catalog');
let currentType='Estados::Fases::Fase';
function typeList(){const term=normalize($('type-search').value);$('type-list').innerHTML=Object.keys(model.types).sort().filter(q=>normalize(q).includes(term)).map(q=>`<button type="button" data-type="${esc(q)}" aria-current="${q===currentType}">${esc(q)} <span class="source">(${esc(model.types[q].kind)})</span></button>`).join('');}
function showType(q){currentType=q;const c=model.types[q],bases=c.bases.length?'<p>Herda de: <code>'+esc(c.bases.join(', '))+'</code></p>':'',fields=c.fields.map(f=>`<tr><td><code>${esc(f.access+' '+f.name)}</code></td><td><code>${esc(f.type)}</code>${f.static?' · static':''}</td></tr>`).join(''),methods=c.methods.map(m=>`${m.access} ${m.static?'static ':''}${m.name}(${m.parameters.join(', ')})${m.tail}${m.return?' : '+m.return:''}${m.abstract?' [abstrato]':''}`).join('\n'),rels=model.relations.filter(r=>r.a===q).map(r=>r.kind+' → '+r.b+(r.label?' ['+r.label+']':'')).join('\n');$('type-detail').innerHTML=`<h2>${esc(q+c.template)}</h2><p class="source">${esc(c.kind)}${c.abstract?' · abstrata':''}${c.local?' · auxiliar local':''} · ${esc(c.source)}:${c.line}</p>${bases}${c.values.length?'<h3>Valores</h3><pre>'+esc(c.values.join('\n'))+'</pre>':''}${fields?'<h3>Atributos declarados</h3><table class="members"><thead><tr><th>Membro</th><th>Tipo</th></tr></thead><tbody>'+fields+'</tbody></table>':''}${methods?'<h3>Operações declaradas</h3><pre>'+esc(methods)+'</pre>':''}${c.friends.length?'<h3>Acesso friend</h3><pre>'+esc(c.friends.join('\n'))+'</pre>':''}${rels?'<h3>Relações de saída</h3><pre>'+esc(rels)+'</pre>':''}`;typeList();}
$('type-list').addEventListener('click',e=>{const b=e.target.closest('[data-type]');if(b)showType(b.dataset.type);});$('type-search').addEventListener('input',typeList);showDiagram(current);showType(currentType);
</script>
</body></html>'''

def data_json(value):
    return json.dumps(value,ensure_ascii=False).replace('</',r'<\/')

page=(PAGE.replace('__REVISION__',REVISION_LABEL).replace('__SUMMARY__',SUMMARY)
      .replace('__MODULES__',str(COUNTS['modules'])).replace('__LOCALS__',spelled(COUNTS['locals']))
      .replace('__DIAGRAMS__',data_json(DIAGRAMS)).replace('__SVGS__',data_json(SVG)).replace('__MODEL__',data_json(MODEL)))
(OUT/'index.html').write_text(page)

FONTS=Path('/usr/share/fonts/truetype/dejavu')
for name,file in [('DejaVu Sans','DejaVuSans.ttf'),('DejaVu Sans-Bold','DejaVuSans-Bold.ttf'),('DejaVu Sans-Oblique','DejaVuSans-Oblique.ttf'),('DejaVu Sans-BoldOblique','DejaVuSans-BoldOblique.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(FONTS/file)))
pdfmetrics.registerFontFamily('DejaVu Sans',normal='DejaVu Sans',bold='DejaVu Sans-Bold',italic='DejaVu Sans-Oblique',boldItalic='DejaVu Sans-BoldOblique')
INK=HexColor('#223247'); MUTED=HexColor('#5D6D80'); LINE=HexColor('#D8E0E9'); ACCENT=HexColor('#355E4A')
TEXT=ParagraphStyle('texto',fontName='DejaVu Sans',fontSize=10,leading=15,textColor=INK,spaceAfter=10)
SMALL=ParagraphStyle('pequeno',parent=TEXT,fontSize=8,leading=12)
TABLETEXT=ParagraphStyle('tabela',parent=TEXT,fontSize=8.2,leading=11)
c=canvas.Canvas(str(PDF),pagesize=A4,pageCompression=1)
c.setTitle('UML completo do Zombies++')
c.setAuthor('Documentação técnica do projeto Zombies++')
c.setSubject('Classes, componentes, casos de uso, estados, sequências e atividades extraídos do código C++.')
page_number=0
PAGE_RECORDS=[]

def begin(size,title,section,anchor=None):
    global page_number
    page_number+=1
    c.setPageSize(size)
    w,h=size
    c.setFillColor(white);c.rect(0,0,w,h,fill=1,stroke=0)
    c.setFillColor(ACCENT);c.setFont('DejaVu Sans-Bold',9)
    c.drawString(42,h-31,'ZOMBIES++  /  '+section.upper())
    c.setFillColor(INK);c.setFont('DejaVu Sans-Bold',20)
    c.drawString(42,h-60,title)
    c.setStrokeColor(LINE);c.line(42,h-77,w-42,h-77)
    c.setFillColor(MUTED);c.setFont('DejaVu Sans',8)
    c.drawString(42,22,'UML da implementação · '+REVISION_LABEL)
    c.drawRightString(w-42,22,str(page_number))
    if anchor:
        c.bookmarkPage(anchor);c.addOutlineEntry(title,anchor,0,False)
    PAGE_RECORDS.append({'page':page_number,'title':title,'width':w,'height':h})
    return h-99

def para(text,y,width=None,style=TEXT,x=42):
    p=Paragraph(text,style)
    pw=width or A4[0]-84
    _,ph=p.wrap(pw,10000)
    p.drawOn(c,x,y-ph)
    return y-ph-10

def table(data,widths,y,header=True):
    converted=[[Paragraph(html.escape(str(v)),TABLETEXT) for v in row] for row in data]
    t=Table(converted,colWidths=widths,repeatRows=1)
    cmds=[('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),('LINEBELOW',(0,0),(-1,0),.6,LINE),('LINEBELOW',(0,1),(-1,-1),.25,LINE)]
    if header:cmds.append(('BACKGROUND',(0,0),(-1,0),HexColor('#EEF3F0')))
    t.setStyle(TableStyle(cmds))
    _,th=t.wrap(sum(widths),10000)
    if y-th<42:raise ValueError('Tabela excede pagina')
    t.drawOn(c,42,y-th)
    return y-th-12

y=begin(A4,'UML completo do projeto','análise',anchor='inicio')
y=para(f"<b>{COUNTS['files']} arquivos C++ próprios analisados</b><br/>{COUNTS['headers']} cabeçalhos e {COUNTS['sources']} fontes · {COUNTS['classes']} classes · {COUNTS['structs']} structs · {COUNTS['enums']} enums · {COUNTS['diagrams']} diagramas.",y)
y=para('Esta documentação representa o código existente. Os tipos e membros foram extraídos por árvore sintática, e as relações de propriedade e os fluxos foram conferidos nas implementações. SFML e nlohmann::json aparecem como dependências externas.',y)
y=para('<b>Estrutura central.</b> Jogo inicializa serviços e telas. Gerenciador_Estados possui as telas e delega ao estado ativo; gráficos e eventos cuidam da janela e da entrada. Fase herda de Estado e coordena listas, colisões, sessão, eventos, câmera, painel e persistência.',y)
y=para('<b>Simulação.</b> Logica::Mundo fornece referências temporárias aos objetos da Fase. Logica::simular executa um passo fixo de 1/60 segundo; funções puras implementam movimento e decisões de IA. A câmera e o descarte visual não interrompem a simulação das entidades.',y)
y=para('<b>Persistência.</b> Três slots guardam snapshots completos, backups e RNG; a leitura e a escrita passam pelo DAO selecionado (DaoJson ou DaoTexto). Serializador tem acesso friend. A retomada valida listas temporárias antes da troca. Resultados de tempo e pontos ficam em repositórios distintos, com deduplicação pelo ID da partida.',y)
y=para('<b>Como ler.</b> A vista 01 dá o mapa geral; 02 a 14 detalham os subsistemas; 15 contém todos os membros numa única prancha. As vistas 16 a 25 explicam componentes e comportamento. O tamanho das páginas dos diagramas acompanha o desenho para preservar os textos ao ampliar.',y)
y=para('O visualizador <b>docs/uml/index.html</b> inclui zoom e catálogo pesquisável. Os fontes editáveis estão em <b>docs/uml/plantuml</b>, e o modelo com arquivos, linhas e hashes está em <b>docs/uml/modelo-uml.json</b>.',y)
c.showPage()

y=begin(A4,'Notação e decisões do modelo','referência',anchor='notacao')
y=para('<b>+</b> público · <b>#</b> protegido · <b>-</b> privado. Sublinhado: static. Itálico: abstrato. Triângulo vazio: herança; losango cheio: composição; seta contínua: associação; seta tracejada: dependência.',y)
y=para('<b>«module»</b> agrupa funções livres, sem inventar classes C++. <b>«struct»</b> indica um struct, <b>«local»</b> um auxiliar definido numa função e <b>«legado»</b> um tipo preservado fora do fluxo principal. Parâmetros padrão e inicializadores são omitidos nas vistas para reduzir a largura.',y)
y=table([
    ['Padrão','Participantes reais'],
    ['Singleton','Gerenciadores de gráficos, eventos e estados; Slots e serviços compartilhados. Colisões pertence à Fase.'],
    ['State','Estado e telas concretas; Gerenciador_Estados delega ao estado ativo.'],
    ['Observer','Eventos notifica Pontuacao e ObservadorSom. Efeitos recebe pelo serviço de áudio.'],
    ['Strategy','CriterioResultado, CriterioPontos e CriterioTempo; classificação dos repositórios.'],
    ['Iterator','Lista<TL>::Iterador percorre os nós da lista acadêmica.'],
    ['DAO','DaoPartida define ler e salvar; DaoJson e DaoTexto implementam os formatos; Slots escolhe pelo Formato.'],
], [90,A4[0]-174],y)
y=para('<b>Fidelidade ao código.</b> Pause e Ranking herdam de Estado; Botao está em Estados::Menu, no singular. Os observadores de teclado existem, mas o loop atual encaminha sf::Event diretamente para Estado::tratar_evento. Preferências, controles e seleção de slots são modos internos das telas.',y)
y=para('<b>Regras de resultado.</b> Tempo: vitória sem assistência. Pontos: total positivo sem assistência, mesmo após derrota. F2 pode recuperar checkpoint antes de confirmar nomes e marca a tentativa como assistida. A vitória na fase 1 em dupla avança para a fase 2 em dupla, preservando o tempo total.',y)
y=para('<b>Retomada e falhas.</b> Continuar recupera a fase ativa ou Nome com resultado pendente. Partida finalizada com nomes confirmados é recusada. Entrar em pausa interrompe a simulação mesmo se salvar falhar; fechar a janela exige salvamento bem-sucedido. Derrota é verificada antes de vitória.',y)
c.showPage()

y=begin(A4,'Índice de diagramas','navegação',anchor='indice')
for d in DIAGRAMS:
    label=d['id'][:2]+'  '+d['title'].split(' | ')[-1]
    p=Paragraph(html.escape(label),TABLETEXT)
    _,ph=p.wrap(A4[0]-185,40)
    p.drawOn(c,48,y-ph)
    c.setFillColor(MUTED);c.setFont('DejaVu Sans',8)
    c.drawRightString(A4[0]-45,y-9,d['kind'])
    c.linkRect('',d['id'],(42,y-ph-3,A4[0]-42,y+1),relative=0,thickness=0)
    y-=max(21,ph+6)
    if y<50:raise ValueError('Indice excede pagina')
c.showPage()

for d in DIAGRAMS:
    drawing=svg2rlg(str(OUT/'svg'/f"{d['id']}.svg"))
    if not drawing:raise ValueError('SVG sem desenho: '+d['id'])
    scale=.85
    size=(max(landscape(A3)[0],drawing.width*scale+84),max(landscape(A3)[1],drawing.height*scale+215))
    if max(size)>14000:raise ValueError('Pagina PDF excede limite: '+d['id'])
    title=d['id'][:2]+' · '+d['title'].split(' | ')[-1]
    y=begin(size,title,d['kind'],anchor=d['id'])
    para(d['description'],y,min(size[0]-84,1050),TEXT)
    drawing.scale(scale,scale)
    x=(size[0]-drawing.width*scale)/2
    y0=53+(size[1]-215-drawing.height*scale)/2
    renderPDF.draw(drawing,c,x,y0)
    c.showPage()

entries=sorted(MODEL['types'].items())
page_chunks=[entries[i:i+16] for i in range(0,len(entries),16)]
for num,chunk in enumerate(page_chunks,1):
    size=landscape(A4)
    y=begin(size,f'Catálogo de tipos · {num}/{len(page_chunks)}','rastreabilidade',anchor=f'catalogo-{num}')
    table([['Nome qualificado','Categoria','Origem (arquivo:linha)']]+[[q+c0['template'],c0['kind']+(' / abstrato' if c0['abstract'] else '')+(' / local' if c0['local'] else ''),c0['source']+':'+str(c0['line'])] for q,c0 in chunk],[320,95,size[0]-499],y)
    c.showPage()
c.save()

reader=PdfReader(str(PDF))
assert len(reader.pages)==page_number
assert all(page.extract_text().strip() for page in reader.pages)
validation={'pages':page_number,'diagrams':len(DIAGRAMS),'types':len(MODEL['types']),
            'pdf_bytes':PDF.stat().st_size,'html_bytes':(OUT/'index.html').stat().st_size,'page_index':PAGE_RECORDS}
(OUT/'validacao-entrega.json').write_text(json.dumps(validation,ensure_ascii=False,indent=2))

PACKAGE=OUT/'uml-zombies-completo.zip'
with zipfile.ZipFile(PACKAGE,'w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(OUT.rglob('*')):
        if p.is_file() and p.suffix in {'.puml','.svg','.html','.md','.py','.json','.mdj','.js'} and 'graphify-out' not in p.relative_to(OUT).parts:
            z.write(p,Path('uml-zombies')/'docs'/'uml'/p.relative_to(OUT))
    z.write(PDF,'uml-zombies/output/pdf/uml-projeto-zombies.pdf')
print(json.dumps({k:v for k,v in validation.items() if k!='page_index'},ensure_ascii=False))
print('PDF:',PDF)
print('Visualizador:',OUT/'index.html')
print('Pacote:',PACKAGE)
