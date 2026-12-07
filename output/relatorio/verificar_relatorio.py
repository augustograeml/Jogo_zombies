#!/usr/bin/env python3
"""Verificação de aceite do relatório final contra o modelo do professor.

Uso: python3 verificar_relatorio.py [Relatorio_Final_Zombies.docx]
Sai com 0 somente se todas as verificações passarem.
"""
import re, subprocess, sys
from pathlib import Path
from docx import Document
from docx.oxml.ns import qn

AQUI = Path(__file__).resolve().parent
DOCX = Path(sys.argv[1]) if len(sys.argv) > 1 else AQUI / 'Relatorio_Final_Zombies.docx'
PDF = DOCX.with_suffix('.pdf')

FONTE = 'Times New Roman'
SECOES = ['INTRODUÇÃO', 'EXPLICAÇÃO DO SOFTWARE',
          'DESENVOLVIMENTO DO SOFTWARE NA VERSÃO ORIENTADA A OBJETOS',
          'TABELA DE CONCEITOS UTILIZADOS E NÃO UTILIZADOS', 'DISCUSSÃO E CONCLUSÕES',
          'DIVISÃO DO TRABALHO', 'AGRADECIMENTOS', 'REFERÊNCIAS']
REQUISITOS = [
    ('Apresentar graficamente menu de opções aos usuários do Jogo, no qual pode-se escolher fases, ver colocação (ranking) de jogadores e demais opções pertinentes', 5),
    ('Permitir um ou dois jogadores com representação gráfica aos usuários do Jogo, sendo que no último caso os dois jogam de maneira concomitante', 5),
    ('Disponibilizar ao menos duas fases que podem ser jogadas sequencialmente ou selecionadas via menu, nas quais jogadores tentam neutralizar inimigos e vice-versa', 5),
    ("Ter pelo menos três tipos distintos de inimigos, cada qual com sua representação gráfica, sendo que ao menos um lança projétil e um é um 'Chefão'", 15),
    ('Ter em cada fase ao menos dois tipos de inimigos com número aleatório de instâncias (respeitando limites mínimos e máximos)', 10),
    ('Ter três tipos de obstáculos, cada qual com sua representação gráfica, sendo que ao menos um causa dano ao jogador se colidirem', 10),
    ('Ter em cada fase ao menos dois tipos de obstáculos com número aleatório de instâncias', 10),
    ('Ter em cada fase um cenário de jogo constituído por obstáculos e plataformas sobre as quais há inimigos e sobre as quais os jogadores podem subir', 10),
    ('Gerenciar colisões entre jogador, inimigos, projéteis e obstáculos, bem como aplicar efeito de gravidade no âmbito do jogo de plataforma 2D', 10),
    ('Permitir salvar nome e pontuação do usuário no ranking, bem como pausar, salvar e recuperar a jogada atual em pelo menos dois formatos diferentes (p. ex. TXT e JSON) por meio do padrão DAO', 20),
]

falhas, avisos = [], []


def norma(t):
    return re.sub(r'\s+', ' ', t).strip()


def ok(cond, msg):
    if not cond:
        falhas.append(msg)


d = Document(DOCX)
corpo = d.element.body
paras = d.paragraphs
textos = [norma(p.text) for p in paras]

# 1. Página e margens
s = d.sections[0]
for nome, val, alvo in [('largura', s.page_width.cm, 21), ('altura', s.page_height.cm, 29.7),
                        ('margem superior', s.top_margin.cm, 2.5), ('margem inferior', s.bottom_margin.cm, 2.5),
                        ('margem esquerda', s.left_margin.cm, 3.0), ('margem direita', s.right_margin.cm, 3.0)]:
    ok(abs(val - alvo) < 0.05, f'{nome} = {val:.2f} cm (esperado {alvo})')

# 2. Fonte: todo rFonts do documento declara Times New Roman e não usa fonte de tema
rfonts = list(corpo.iter(qn('w:rFonts'))) + list(d.styles.element.iter(qn('w:rFonts')))
ruins = [r.attrib for r in rfonts if any('Theme' in a for a in r.attrib)
          or any(r.get(qn(k)) not in (None, FONTE) for k in ('w:ascii', 'w:hAnsi', 'w:cs'))]
ok(not ruins, f'rFonts fora do padrão (tema ou outra fonte): {len(ruins)} — ex.: {ruins[:2]}')
tam = {norma(st.name): st.font.size.pt for st in d.styles if getattr(st, 'font', None) is not None and st.font.size is not None}
ok(abs((tam.get('Normal') or 0) - 12) < 0.01, f"estilo Normal com {tam.get('Normal')} pt (esperado 12)")

# 3. Ordem das seções e parágrafos da introdução
pos = []
for sec in SECOES:
    achado = [i for i, t in enumerate(textos) if t == sec]
    ok(len(achado) == 1, f'seção "{sec}" encontrada {len(achado)} vez(es)')
    pos.append(achado[0] if achado else -1)
ok(pos == sorted(pos) and -1 not in pos, 'seções fora da ordem do modelo')
i_intro = pos[0] if pos[0] >= 0 else 0
n_intro = sum(1 for t in textos[i_intro + 1:pos[1]] if t)
ok(n_intro == 4, f'introdução com {n_intro} parágrafos (esperado 4)')

# 4. Resumo e abstract
def trecho(inicio, fim):
    a = next((i for i, t in enumerate(textos) if t.startswith(inicio)), None)
    b = next((i for i, t in enumerate(textos) if t.startswith(fim) and a is not None and i >= a), None)
    if a is None:
        return ''
    return textos[a][len(inicio):].lstrip(' -') + (' ' + ' '.join(textos[a + 1:b]) if b else '')
for rotulo, fim in (('Resumo', 'Palavras-chave:'), ('Abstract', 'Key-words:')):
    t = trecho(rotulo, fim)
    n = len(t.split())
    ok(0 < n <= 200, f'{rotulo} com {n} palavras (máximo 200)')
for rotulo in ('Palavras-chave:', 'Key-words:'):
    t = next((x for x in textos if x.startswith(rotulo)), '')
    n = len([k for k in t[len(rotulo):].split(',') if k.strip()])
    ok(0 < n <= 4, f'{rotulo[:-1]} com {n} itens (máximo 4)')

# 5. Sequência de blocos: legenda de tabela acima, legenda de figura abaixo
filhos = list(corpo.iterchildren())
def txt(el):
    return norma(''.join(t.text or '' for t in el.iter(qn('w:t'))))
n_tab = n_fig = 0
for k, el in enumerate(filhos):
    if el.tag == qn('w:tbl') and el.find('.//' + qn('w:drawing')) is not None:
        # figuras lado a lado (em duas colunas): a legenda vem logo abaixo de cada imagem, dentro da célula
        linhas = el.findall(qn('w:tr'))
        for j in range(len(linhas[0].findall(qn('w:tc')))):
            if linhas[0].findall(qn('w:tc'))[j].find('.//' + qn('w:drawing')) is not None:
                n_fig += 1
                ok(j < len(linhas[1].findall(qn('w:tc'))) and txt(linhas[1].findall(qn('w:tc'))[j]).startswith(f'Figura {n_fig}.'),
                   f'figura {n_fig} sem legenda abaixo (lado a lado)')
        continue
    if el.tag == qn('w:tbl'):
        n_tab += 1
        ok(k > 0 and txt(filhos[k - 1]).startswith(f'Tabela {n_tab}.'), f'tabela {n_tab} sem legenda acima')
    if el.tag == qn('w:p') and el.find('.//' + qn('w:drawing')) is not None:
        n_fig += 1
        ok(k + 1 < len(filhos) and txt(filhos[k + 1]).startswith(f'Figura {n_fig}.'), f'figura {n_fig} sem legenda abaixo')
ok(n_tab == 4, f'{n_tab} tabelas (esperado 4: requisitos, conceitos, justificativas, divisão do trabalho)')
ok(n_fig >= 3, f'{n_fig} figuras (esperado ao menos 3)')

# 6. Tabela 1: requisitos literais e pesos somando 100
tab1 = next(t for t in d.tables if not t._tbl.findall('.//' + qn('w:drawing')))
linhas = [[norma(c.text) for c in r.cells] for r in tab1.rows[1:]]
ok(len(linhas) == 10, f'Tabela 1 com {len(linhas)} requisitos (esperado 10)')
for n, (req, peso) in enumerate(REQUISITOS, 1):
    alvo = [l for l in linhas if l[0] == str(n)]
    ok(bool(alvo), f'Tabela 1 sem a linha do requisito {n}')
    if alvo:
        ok(alvo[0][1] == norma(req), f'requisito {n} não está com o texto literal do professor')
        ok(alvo[0][2] == str(peso), f'requisito {n} com peso {alvo[0][2]} (esperado {peso})')
        ok(alvo[0][3].startswith('Requisito previsto inicialmente e realizado'), f'requisito {n} sem a expressão de situação do modelo')

# 7. Citações no texto, em ordem, e referências citadas
i_ref = pos[-1]
texto_corpo = ' '.join(textos[:i_ref])
citados = [int(x) for x in re.findall(r'\[(\d+)\]', texto_corpo)]
ordem = list(dict.fromkeys(citados))
refs = [t for t in textos[i_ref + 1:] if re.match(r'\[\d+\]', t)]
ok(ordem == list(range(1, len(refs) + 1)) and len(refs) == 4,
   f'citações no texto {ordem} x referências listadas {len(refs)}')

# 8. Conteúdo proibido / forma
cheio = ' '.join(textos).lower()
for termo in ('machine learning', 'ferramenta de ia', 'chatgpt', 'codex', 'histórico git', 'pasta de testes'):
    ok(termo not in cheio, f'termo indevido no relatório: "{termo}"')
ok('–' not in ' '.join(textos), 'relatório contém en dash')
ok('augusto césar graeml' not in cheio and 'augusto' not in cheio, 'relatório contém autoria removida')

# 9. PDF
if PDF.exists():
    info = subprocess.run(['pdfinfo', str(PDF)], capture_output=True, text=True).stdout
    m = re.search(r'Pages:\s+(\d+)', info)
    ok(m and int(m.group(1)) <= 12, f'PDF com {m.group(1) if m else "?"} páginas (máximo 12)')
    fontes = subprocess.run(['pdffonts', str(PDF)], capture_output=True, text=True).stdout
    fora = sorted({l.split()[0].split('+')[-1] for l in fontes.splitlines()[2:]
                   if l.strip() and 'LiberationSerif' not in l and 'TimesNewRoman' not in l})
    ok(not fora, f'PDF embute fonte fora da família Times: {fora}')
else:
    falhas.append('PDF não encontrado ao lado do DOCX')

print(f'Arquivo: {DOCX.name} | tabelas: {n_tab} | figuras: {n_fig} | referências: {len(refs)} | citações: {ordem}')
if falhas:
    print(f'FALHA ({len(falhas)}):')
    for f in falhas:
        print('  -', f)
    sys.exit(1)
print('OK: todas as verificações passaram.')
