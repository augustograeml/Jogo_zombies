#!/usr/bin/env python3
"""Gera um PDF de uma página só com o Diagrama de Classes do Zombies++.

Uso (na raiz do repositório):
    uv run --with reportlab --with svglib python output/uml/gerar_pdf_classes.py

Usa a prancha 15 de docs/uml/svg (todos os tipos, membros declarados e
relações), já renderizada, com a mesma diagramação vetorial de docs/uml/empacotar.py.
A página traz apenas o título e o desenho, sem o círculo com "E" antes do nome dos enums.
"""
import re
import tempfile
from pathlib import Path

from reportlab.graphics import renderPDF
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A3, landscape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from svglib.svglib import svg2rlg

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
UML = RAIZ / 'docs' / 'uml'
DESTINO = RAIZ / 'entrega' / 'Zombies_DiagramaDeClasses.pdf'
PRANCHA = '15-classes-completo'
TITULO = 'Diagrama de Classes'
FONTE = 'DejaVu Sans-Bold'
# Na prancha, cada enum tem um círculo (#EB937F) com a letra "E" em traço, logo antes do nome.
MARCA_ENUM = re.compile(r'<ellipse[^>]*fill="#EB937F"[^>]*/>\s*<path[^>]*fill="#000"/>'
                        r'(?P<texto>\s*<text[^>]*>[^<]*</text>)')


def atributos(marcacao):
    return dict(re.findall(r'([\w:-]+)="([^"]*)"', marcacao))


def sem_marca(entidade):
    """Tira o círculo com "E" de uma caixa de enum e centraliza o nome; devolve a caixa e 1 se mexeu."""
    marca = MARCA_ENUM.search(entidade)
    if not marca:
        return entidade, 0
    caixa = atributos(re.search(r'<rect[^>]*>', entidade).group(0))
    texto = marca.group('texto')
    atributos_texto = atributos(texto)
    if 'textLength' in atributos_texto:
        centro = float(caixa['x']) + (float(caixa['width']) - float(atributos_texto['textLength'])) / 2
        texto = re.sub(r'\bx="[^"]*"', f'x="{centro:.3f}"', texto, count=1)
    return entidade[:marca.start()] + texto + entidade[marca.end():], 1


pdfmetrics.registerFont(TTFont(FONTE, '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))

svg = (UML / 'svg' / f'{PRANCHA}.svg').read_text()
# O título interno da prancha (sem acentos) dá lugar ao título da página.
svg, trocas = re.subn(r'<g class="title"[^>]*>.*?</g>', '', svg, count=1, flags=re.S)
if trocas != 1:
    raise ValueError('Título interno da prancha não encontrado: ' + PRANCHA)
pecas, removidos, pos = [], 0, 0
for entidade in re.finditer(r'<g class="entity"[^>]*>.*?</g>', svg, flags=re.S):
    caixa, n = sem_marca(entidade.group(0))
    removidos += n
    pecas += [svg[pos:entidade.start()], caixa]
    pos = entidade.end()
pecas.append(svg[pos:])
svg = ''.join(pecas)
declarados = len(re.findall(r'^\s*enum\s', (UML / 'plantuml' / f'{PRANCHA}.puml').read_text(), flags=re.M))
if removidos != declarados:
    raise ValueError(f'Marcadores de enum: {removidos} removidos de {declarados} declarados')

temporario = {'dir': '/tmp/opencode'} if Path('/tmp/opencode').is_dir() else {}
with tempfile.NamedTemporaryFile('w', suffix='.svg', encoding='utf-8', **temporario) as arquivo:
    arquivo.write(svg)
    arquivo.flush()
    desenho = svg2rlg(arquivo.name)
if not desenho:
    raise ValueError('SVG sem desenho: ' + PRANCHA)
ESCALA = .85
desenho.scale(ESCALA, ESCALA)
dw, dh = desenho.width * ESCALA, desenho.height * ESCALA
largura = max(landscape(A3)[0], dw + 84)
altura = max(landscape(A3)[1], dh + 130)  # título em cima, margem de 40 pt embaixo
if max(largura, altura) >= 14000:
    raise ValueError('Página PDF excede o limite de 14000 pt')

c = canvas.Canvas(str(DESTINO), pagesize=(largura, altura), pageCompression=1)
c.setTitle('Diagrama de Classes do Zombies++')
c.setAuthor('Documentação técnica do projeto Zombies++')
c.setSubject('Diagrama de Classes extraído do código C++ do projeto.')
c.setFillColor(white)
c.rect(0, 0, largura, altura, fill=1, stroke=0)
c.setFillColor(HexColor('#223247'))
c.setFont(FONTE, 20)
c.drawString(42, altura - 60, TITULO)
renderPDF.draw(desenho, c, (largura - dw) / 2, 40 + (altura - 130 - dh) / 2)
c.showPage()
c.save()
print(DESTINO)
print(f'página: {largura / 72 * 2.54:.0f} x {altura / 72 * 2.54:.0f} cm | marcadores de enum removidos: {removidos}')
