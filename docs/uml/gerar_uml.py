#!/usr/bin/env python3
"""Extrai declarações C++ próprias e gera as vistas estruturais em PlantUML.

Requer tree-sitter e tree-sitter-cpp. Não executa nem modifica o jogo.
As relações de propriedade de ponteiros e as dependências entre módulos foram
conferidas nas implementações, além da extração sintática dos cabeçalhos.
"""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import tree_sitter
import tree_sitter_cpp

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
SRC = OUT / 'plantuml'
SRC.mkdir(exist_ok=True)
PARSER = tree_sitter.Parser(tree_sitter.Language(tree_sitter_cpp.language()))
EXCLUDED = {'SFML-local', '.git', 'build', 'tests', 'docs'}
HEADERS = sorted(p for p in ROOT.rglob('*.h') if not any(x in EXCLUDED for x in p.relative_to(ROOT).parts) and p.name != 'json.h')
SOURCES = sorted((ROOT / 'src').glob('*.cpp'))
MODEL = {}
FUNCTIONS = {}

def clean(s):
    return re.sub(r'\s+', ' ', s).strip()

def txt(n, data):
    return data[n.start_byte:n.end_byte].decode() if n else ''

def descendants(n):
    yield n
    for c in n.named_children:
        yield from descendants(c)

def method_node(n):
    return next((c for c in descendants(n) if c.type == 'function_declarator'), None)

def name_of(n, data):
    if n is None:
        return ''
    child = n.child_by_field_name('declarator')
    return name_of(child, data) if child else clean(txt(n, data))

def parse_method(n, data, access):
    declaration = n.child_by_field_name('declarator')
    f = method_node(declaration) if declaration else None
    if not f:
        return None
    name = name_of(f.child_by_field_name('declarator'), data)
    params_node = f.child_by_field_name('parameters')
    params = []
    if params_node:
        for p in params_node.named_children:
            if p.type == 'comment':
                continue
            value = p.child_by_field_name('default_value')
            end = value.start_byte if value else p.end_byte
            param = data[p.start_byte:end].decode().rstrip(' =')
            params.append(clean(param))
    prefix = clean(data[n.start_byte:f.start_byte].decode())
    suffix = clean(data[f.end_byte:(n.child_by_field_name('body') or n).start_byte].decode()) if n.child_by_field_name('body') else clean(data[f.end_byte:n.end_byte].decode())
    pure = bool(re.search(r'=\s*0\s*;', suffix))
    static = 'static' in prefix.split()
    result = re.sub(r'\b(?:virtual|static|inline|explicit|constexpr)\b', '', prefix).strip()
    # Quando o declarador de função está dentro de um pointer/reference declarator,
    # o * / & do retorno é incluído no prefixo acima.
    tail = ' const' if any(c.type == 'type_qualifier' and txt(c,data) == 'const' for c in f.named_children) else ''
    if '= delete' in suffix:
        tail += ' [delete]'
    if 'noexcept' in txt(f,data):
        tail += ' noexcept'
    return {'name': name, 'parameters': params, 'return': clean(result), 'tail': tail,
            'access': access, 'static': static, 'abstract': pure, 'line': n.start_point[0]+1,
            'signature': clean(txt(f,data))}

def parse_field(n, data, access):
    typ = n.child_by_field_name('type')
    if not typ:
        return []
    prefix = clean(data[n.start_byte:typ.start_byte].decode())
    base_type = clean(txt(typ,data))
    fields = []
    for i,c in enumerate(n.children):
        if n.field_name_for_child(i) != 'declarator':
            continue
        value = c.child_by_field_name('value')
        if c.type == 'init_declarator':
            c = c.child_by_field_name('declarator')
        name = name_of(c,data)
        dtext = clean(txt(c,data))
        match = re.search(r'[A-Za-z_]\w*$', name)
        if not match:
            continue
        name = match.group()
        extra = dtext.replace(name,'',1).strip()
        qualifiers = 'const ' if 'const' in prefix.split() else ''
        fields.append({'name':name,'type':clean(qualifiers+base_type+extra),'access':access,
                       'static':'static' in prefix.split(),'line':n.start_point[0]+1})
    return fields

def walk(n, data, path, scope=(), local=False):
    if n.type == 'namespace_definition':
        name = clean(txt(n.child_by_field_name('name'),data))
        body = n.child_by_field_name('body')
        for c in body.named_children if body else []:
            walk(c,data,path,scope+tuple(name.split('::')) if name else scope,local)
        return
    if n.type in {'class_specifier','struct_specifier','enum_specifier'}:
        body = n.child_by_field_name('body')
        name = clean(txt(n.child_by_field_name('name'),data))
        if not body or not name:
            return  # forward declarations / anonymous types
        qname = '::'.join((*scope,name))
        if local:
            qname = f'{path.stem}::local::{name}'
        template = ''
        if n.parent.type == 'template_declaration':
            param_node = n.parent.child_by_field_name('parameters')
            if param_node:
                parameters = re.findall(r'\b(?:class|typename)\s+(\w+)', txt(param_node,data))
                template = '<'+', '.join(parameters)+'>'
        bases_node = next((c for c in n.named_children if c.type=='base_class_clause'),None)
        bases = [clean(txt(c,data)) for c in bases_node.named_children if c.type in {'type_identifier','qualified_identifier','template_type'}] if bases_node else []
        item={'name':name,'qualified':qname,'scope':list(scope),'template':template,
              'kind':n.type.split('_')[0], 'source':str(path.relative_to(ROOT)),
              'line':n.start_point[0]+1,'bases':bases,'fields':[],'methods':[],
              'values':[],'friends':[],'local':local,'abstract':False}
        access = '+' if item['kind'] in {'struct','enum'} else '-'
        for c in body.named_children:
            if c.type == 'access_specifier':
                access={'public':'+','private':'-','protected':'#'}[txt(c,data)]
            elif c.type == 'enumerator':
                item['values'].append(clean(txt(c,data)))
            elif c.type == 'friend_declaration':
                item['friends'].append(clean(txt(c,data)).removeprefix('friend class ').rstrip(';'))
            elif c.type in {'function_definition','declaration','field_declaration'}:
                declared_type = c.child_by_field_name('type')
                if declared_type and declared_type.type in {'class_specifier','struct_specifier','enum_specifier'}:
                    walk(declared_type,data,path,(*scope,name),local)
                m=parse_method(c,data,access)
                if m:
                    item['methods'].append(m)
                else:
                    item['fields'].extend(parse_field(c,data,access))
            elif c.type in {'class_specifier','struct_specifier','enum_specifier','template_declaration'}:
                walk(c,data,path,(*scope,name),local)
        item['abstract']=any(m['abstract'] for m in item['methods'])
        if qname=='Estados::Fases::Fase':
            item['abstract']=True # Ente::executar e Estado::executar são puramente virtuais.
        MODEL[qname]=item
        return
    if n.type in {'function_definition','declaration'} and not local:
        m=parse_method(n,data,'+')
        if m and path.suffix=='.h':
            FUNCTIONS.setdefault(str(path.relative_to(ROOT)),[]).append((scope,m))
    for c in n.named_children:
        walk(c,data,path,scope,local or n.type=='function_definition')

for path in HEADERS:
    data=path.read_bytes()
    walk(PARSER.parse(data).root_node,data,path)
for path in SOURCES:
    data=path.read_bytes()
    walk(PARSER.parse(data).root_node,data,path)

def resolve(name,scope):
    name=re.sub(r'<.*>','',name).strip()
    for i in range(len(scope),-1,-1):
        candidate='::'.join((*scope[:i],name))
        if candidate in MODEL:
            return candidate
    matches=[q for q in MODEL if q.split('::')[-1]==name]
    return matches[0] if len(matches)==1 else None

def references(value,scope):
    # Ordenado: a ordem de iteracao de um set varia entre processos (hash aleatorio)
    # e mudaria a ordem das relacoes no JSON/PlantUML a cada regeneracao.
    return sorted({q for token in re.findall(r'[A-Za-z_]\w*(?:::[A-Za-z_]\w*)*',value)
                   if (q:=resolve(token,scope))})

# Classes de conveniência de namespaces são marcadas <<module>>: NÃO existem
# como classes C++. Servem apenas para representar funções livres nos diagramas.
MODULE_NAMES={
 'Logica/comportamento.h':'Logica::DecisaoArqueiro',
 'Logica/corpo_a_corpo.h':'Logica::DecisaoCorpo',
 'Logica/entrada.h':'Logica::MapeamentoEntrada',
 'Logica/movimento.h':'Logica::RegrasMovimento',
 'Logica/mundo.h':'Logica::Simulacao',
 'Logica/objetivo.h':'Logica::OrientacaoObjetivo',
 'Persistencia/aleatorio.h':'Persistencia::Aleatorio',
 'Persistencia/arquivo.h':'Persistencia::ArquivoJson',
 'Persistencia/dao_texto.h':'Persistencia::DaoTextoFuncoes',
 'Persistencia/migracao.h':'Persistencia::Migracao',
 'Persistencia/mundo.h':'Persistencia::SnapshotMundo',
 'Animacao/pose.h':'Animacao::Poses',
 'Audio/efeitos.h':'Audio::ServicoAudio',
 'Audio/sintese.h':'Audio::Sintese',
 'Interface/camera.h':'Interface::Vistas',
 'Interface/controles.h':'Interface::EntradaHardware',
 'Interface/painel.h':'Interface::FormatacaoPainel',
 'Interface/preferencias.h':'Interface::Tipografia',
 'Interface/tema.h':'Interface::Tema',
 'Recursos/catalogo.h':'Recursos::Catalogo',
 'Recursos/limites.h':'Recursos::LimitesMundo',
 'Recursos/plataforma.h':'Recursos::Plataformas',
 'Estados/identificador.h':'Estados::Navegacao',
 'Fisica/aabb.h':'Fisica::AABB',
}
for path,funcs in FUNCTIONS.items():
    qname=MODULE_NAMES[path]
    MODEL[qname]={'name':qname.split('::')[-1],'qualified':qname,'scope':qname.split('::')[:-1],
        'kind':'module','source':path,'line':funcs[0][1]['line'],'fields':[],
        'methods':[m for _,m in funcs],'values':[],'bases':[],'friends':[],
        'template':'','local':False,'abstract':False}

REL=[]
def edge(a,b,kind,label='',mult='',evidence='declaracao'):
    if a not in MODEL or b not in MODEL:
        raise ValueError(f'Relação com tipo inexistente: {a} -> {b}')
    if (a!=b or label=='pProx') and not any(r['a']==a and r['b']==b and r['kind']==kind and r['label']==label for r in REL):
        REL.append(dict(a=a,b=b,kind=kind,label=label,multiplicity=mult,evidence=evidence))

POINTER_OWNERS={('Gerenciadores::Gerenciador_Estados','Estados::Estado')}
for q,item in MODEL.items():
    for b in item['bases']:
        if r:=resolve(b,item['scope']):
            edge(q,r,'inheritance')
    for f in item['fields']:
        for r in references(f['type'],item['scope']):
            pointer='*' in f['type'] or '&' in f['type']
            kind='association' if pointer or f['static'] else 'composition'
            if (q,r) in POINTER_OWNERS:
                kind='composition'
            # A lista ligada destrói nós; o nó destrói pinfo. Explicitado abaixo.
            if q=='Listas::Lista' and r=='Listas::Lista::Elemento':
                kind='composition'
            mult='0..*' if any(v in f['type'] for v in ['vector<','list<','Lista<']) else '0..1' if '*' in f['type'] else '1'
            if f['name']=='pPrimeiro':mult='0..1'
            if f['name']=='pProx':mult='0..1'
            if f['name']=='estados':mult='0..11'
            if f['name']=='jogadores' and q=='Estados::Fases::Fase':mult='1'
            if MODEL[r]['kind']=='enum':kind='dependency';mult=''
            edge(q,r,kind,f['name'],mult,f"{item['source']}:{f['line']}")
    for m in item['methods']:
        for r in references(m['return']+' '+' '.join(m['parameters']),item['scope']):
            if not any(e['a']==q and e['b']==r for e in REL):
                edge(q,r,'dependency','assinatura',evidence=f"{item['source']}:{m['line']}")

edge('Listas::Lista::Elemento','Entidades::Entidade','composition','pinfo : TE*\nquando TE = Entidade','1','Listas/lista.h:20')
edge('Listas::Lista::Elemento','Listas::Lista::Elemento','association','pProx','0..1') # documentada no inventário de membros
edge('Listas::ListaEntidade','Entidades::Entidade','dependency','incluir / remover / desenhar')
edge('Gerenciadores::Gerenciador_Eventos','Estados::Estado','dependency','tratar_evento(evento)','', 'src/gerenciador_eventos.cpp:31')
edge('Gerenciadores::Gerenciador_Eventos','Gerenciadores::Gerenciador_Estados','dependency','consulta estado ativo')
edge('Gerenciadores::Gerenciador_Estados','Estados::Fases::Fase','dependency','salvar_partida()')
edge('Estados::Fases::Fase','Logica::Simulacao','dependency','simular(mundo, comandos)')
edge('Estados::Fases::Fase','Persistencia::SnapshotMundo','dependency','capturar / restaurar')
edge('Estados::Fases::Fase','Persistencia::Slots','dependency','salvar(capturar())')
edge('Estados::Fases::Fase','Persistencia::RepositorioRanking','dependency','registrar_resultado')
edge('Estados::Fases::Fase','Persistencia::RepositorioPontos','dependency','registrar_resultado')
edge('Estados::Fases::Fase','Estados::Fases::ConstrutorCenario','dependency','criar_cenario / criar_inimigos')
edge('Estados::Menus::Nome','Estados::Fases::Fase','dependency','registrar resultado / checkpoint')
edge('Estados::Menus::Nome','Estados::Fases::Fase2','dependency','cria fase 2 dupla')
edge('Estados::Menus::Menu_Principal','Persistencia::Slots','dependency','listar / ler / recuperar')
edge('Estados::Menus::Menu_Principal','Estados::Fases::Fase','dependency','retomar partida')
edge('Estados::Menus::Menu_Fase','Estados::Fases::Fase1','dependency','cria')
edge('Estados::Menus::Menu_Fase','Estados::Fases::Fase2','dependency','cria')
edge('Estados::Menus::Ranking','Persistencia::RepositorioRanking','dependency','consultar')
edge('Estados::Menus::Ranking','Persistencia::RepositorioPontos','dependency','consultar')
edge('Interface::PainelPartida','Persistencia::RepositorioRanking','dependency','atualizar_recorde')
edge('Interface::PainelPartida','Persistencia::RepositorioPontos','dependency','atualizar_recorde')
edge('Persistencia::RepositorioRanking','Persistencia::CriterioTempo','dependency','ordena por tempo')
edge('Persistencia::RepositorioPontos','Persistencia::CriterioPontos','dependency','criterio padrao')
edge('Persistencia::SnapshotMundo','Persistencia::Serializador','dependency','cada entidade')
edge('Persistencia::SnapshotMundo','Persistencia::Migracao','dependency','migrar_partida')
edge('Persistencia::SnapshotMundo','Persistencia::Aleatorio','dependency','restaura motor')
edge('Persistencia::Slots','Persistencia::ArquivoJson','dependency','validar: numero / inteiro','', 'src/slots.cpp:33')
edge('Persistencia::Slots','Persistencia::DaoPartida','dependency','DAO selecionado','', 'src/slots.cpp:21')
# Slots instancia os dois DAOs concretos (static locais em dao()/recuperar() e temporarios em ler()/listar()).
edge('Persistencia::Slots','Persistencia::DaoJson','dependency','instancias proprias\ndao() / ler() / listar() / recuperar()','', 'src/slots.cpp:22')
edge('Persistencia::Slots','Persistencia::DaoTexto','dependency','instancias proprias\ndao() / ler() / listar() / recuperar()','', 'src/slots.cpp:23')
edge('Persistencia::DaoJson','Persistencia::ArquivoJson','dependency','ler_json / escrever_json','', 'src/dao_texto.cpp:25')
edge('Persistencia::DaoTextoFuncoes','Persistencia::DaoTexto','dependency','ler_texto / escrever_texto','', 'src/dao_texto.cpp:65')
edge('Jogo','Persistencia::Slots','dependency','definir_validador','', 'src/jogo.cpp:15')
edge('Estados::Menus::Menu_Principal','Persistencia::Formato','dependency','selecionar_formato / formato_atual','', 'src/menu_principal.cpp:97')
edge('Estados::Menus::Pause','Persistencia::Slots','dependency','selecionar_formato / formato_atual','', 'src/pause.cpp:50')
edge('Estados::Menus::Pause','Persistencia::Formato','dependency','Formato::Json / Texto','', 'src/pause.cpp:51')
edge('Persistencia::RepositorioRanking','Persistencia::ArquivoJson','dependency','ler / escrever')
edge('Persistencia::RepositorioPontos','Persistencia::ArquivoJson','dependency','ler / escrever')
edge('Logica::Simulacao','Logica::Mundo','dependency','contexto por referencia')
edge('Logica::Simulacao','Logica::Eventos','dependency','publicar fatos')
edge('Logica::Simulacao','Listas::ListaEntidade','dependency','executar / iterar')
edge('Logica::Simulacao','Gerenciadores::Gerenciador_Colisoes','dependency','perceber terreno / colisoes')
edge('Audio::ObservadorSom','Audio::ServicoAudio','dependency','publicar')
edge('Audio::ServicoAudio','Audio::Efeitos','dependency','receber')
edge('Audio::Efeitos','Audio::Sintese','dependency','sintetizar')
edge('Audio::Efeitos','Audio::Preferencias','dependency','volume')
edge('Entidades::Personagens::Jogador','Logica::RegrasMovimento','dependency','mover / solicitar_salto')
edge('Entidades::Personagens::Arqueiro','Logica::DecisaoArqueiro','dependency','decidir_arqueiro')
edge('Entidades::Personagens::Zumbi','Logica::DecisaoCorpo','dependency','decidir_zumbi')
edge('Entidades::Personagens::Gigante','Logica::DecisaoCorpo','dependency','decidir_gigante')
edge('Gerenciadores::Gerenciador_Colisoes','Fisica::AABB','dependency','resolver')
for q,item in MODEL.items():
    if item['friends']:
        edge('Persistencia::Serializador',q,'dependency','friend: estado interno')

STEREOTYPES={
 'Gerenciadores::Gerenciador_Grafico':'Singleton',
 'Gerenciadores::Gerenciador_Estados':'Singleton, State context',
 'Gerenciadores::Gerenciador_Eventos':'Singleton',
 'Persistencia::Slots':'Singleton',
 'Audio::Efeitos':'Singleton, Observer',
 'Logica::Eventos':'Subject',
 'Logica::Observador':'Observer',
 'Logica::Pontuacao':'Observer',
 'Audio::ObservadorSom':'Observer',
 'Persistencia::CriterioResultado':'Strategy',
 'Persistencia::CriterioPontos':'Strategy',
 'Persistencia::CriterioTempo':'Strategy',
 'Listas::Lista::Iterador':'Iterator',
 'Estados::Estado':'State',
}
COLORS={'Gerenciadores':'#E3EBF4','Entidades':'#E9F2E8','Estados':'#F3EDDB','Observers':'#F4E7E7','Listas':'#E4F1EE','Logica':'#E8E8F6','Persistencia':'#F0E9F5','Audio':'#F6EAD9','Animacao':'#EBF3DE','Interface':'#E1EFF6','Recursos':'#F1EFE7','Fisica':'#F2E4E8','Nucleo':'#E5E9EF'}

def alias(q):return re.sub(r'\W+','_',q)
def group(q):
    if MODEL[q]['local']:return 'Detalhes locais'
    return q.split('::')[0] if '::' in q else 'Nucleo'
def escaped(s):return s.replace('"',"'").replace('{','(').replace('}',')')
def class_def(q,full):
    c=MODEL[q]
    key='enum' if c['kind']=='enum' else 'abstract class' if c['abstract'] else 'class'
    label=c['name']+c['template']
    if c['scope'] and c['scope'][-1] in {'Lista','Ranking'}:
        label=c['scope'][-1]+'::'+label
    st='module' if c['kind']=='module' else 'struct' if c['kind']=='struct' else STEREOTYPES.get(q,'')
    if c['local']:st='local'
    if q in {'Estados::Menu::Botao','Estados::Menus::Textbox','Observers::Observer_Tecla'}:
        st='legado'
    result=[f'{key} "{label}" as {alias(q)}'+(f' <<{st}>>' if st else '')+' {']
    if full:
        for value in c['values']:result.append('  '+escaped(value))
        for f in c['fields']:
            result.append('  '+('{static} ' if f['static'] else '')+f['access']+escaped(f['name']+' : '+f['type']))
        if c['fields'] and c['methods']:result.append('  --')
        for m in c['methods']:
            value=m['name']+'('+', '.join(m['parameters'])+')'+m['tail']+(' : '+m['return'] if m['return'] else '')
            result.append('  '+('{static} ' if m['static'] else '')+('{abstract} ' if m['abstract'] else '')+m['access']+escaped(value))
    result.append('}')
    return '\n'.join(result)

HEADER='''@startuml

skinparam backgroundColor #FFFFFF
skinparam shadowing false
skinparam defaultFontName DejaVu Sans
skinparam defaultFontSize 13
skinparam classAttributeIconSize 0
skinparam classBorderColor #526278
skinparam ArrowColor #526278
skinparam packageBorderColor #A5AFBF
skinparam packageBackgroundColor #FFFFFF
skinparam classBackgroundColor #F5F7FA
skinparam roundcorner 6
skinparam linetype polyline
skinparam nodesep 38
skinparam ranksep 55
skinparam wrapWidth 260
hide empty members
'''
LEGEND='''legend bottom left
  <b>Notacao UML</b>
  + publico | # protegido | - privado
  Sublinhado: static | italico: abstrato
  Triangulo vazio: heranca | losango cheio: composicao
  Seta continua: associacao | seta tracejada: dependencia
  <<module>>: funcoes livres; nao e classe C++
endlegend
'''

DIAGRAMS=[]
def structural(filename,title,names=None,full=True,kinds=None,notes='',desc=''):
    names=sorted(set(names or MODEL.keys()))
    # A prancha completa (15) so roteia com Graphviz e linetype ortho: o Smetana falha
    # (Pshortestpath failed) e, com polyline/curve, o Graphviz descarta uma aresta.
    header=HEADER.replace('skinparam linetype polyline','skinparam linetype ortho') if filename.startswith('15-') else HEADER
    body=header+'title '+title+'\n\n'
    groups=sorted(set(group(q) for q in names))
    for g in groups:
        body+=f'package "{g}" {COLORS.get(g,"#EEEEEE")} {{\n'
        for q in names:
            if group(q)==g:body+=class_def(q,full)+'\n'
        body+='}\n'
    for e in REL:
        if e['a'] not in names or e['b'] not in names or (kinds and e['kind'] not in kinds):continue
        a,b=alias(e['a']),alias(e['b'])
        mult=f' "{e["multiplicity"]}" ' if e['multiplicity'] else ' '
        if e['kind']=='inheritance':line=f'{b} <|-- {a}'
        else:line=a+' '+{'composition':'*-->','association':'-->','dependency':'..>'}[e['kind']]+mult+b
        if e['label']:line+=' : '+e['label'].replace('\n','\\n')
        body+=line+'\n'
    body+=notes+'\n'+LEGEND+'@enduml\n'
    (SRC/f'{filename}.puml').write_text(body)
    DIAGRAMS.append(dict(id=filename,title=title,description=desc,kind='classes',types=names))

def select(*prefixes):
    return [q for q in MODEL if any(q==p or q.startswith(p+'::') for p in prefixes)]

structural('01-visao-geral','Zombies++ | Estrutura geral dos tipos proprios',full=False,
    kinds={'inheritance','composition','association'},desc='Mapa geral de classes, structs, enums e módulos. Os membros aparecem nas vistas detalhadas seguintes.')
structural('02-personagens','Entidades | Base, personagens, IA e animacao',
    ['Ente','Entidades::Entidade','Entidades::Projetil']+select('Entidades::Personagens','Animacao::Corrida','Animacao::Estado','Logica::EstadoMovimento','Logica::Controle','Logica::EstadoArqueiro','Logica::EstadoCorpo','Logica::Alvo'),
    desc='Herança dos personagens, atributos e operações completos, composição dos controladores e posse dos projéteis pelo arqueiro.')
structural('03-obstaculos','Entidades | Obstaculos e interacoes',select('Entidades::Obstaculos')+['Entidades::Entidade','Entidades::Personagens::Jogador'],
    desc='Caixa, espinho, coração, neve e musgo; dependências usadas nas interações e colisões.')
structural('04-gerenciadores','Nucleo | Jogo e gerenciadores',select('Gerenciadores')+['Jogo','Ente','Estados::Estado','Observers::Observer'],
    notes='note bottom of Gerenciadores_Gerenciador_Estados\nPossui e destroi os estados.\n11 posicoes; fases sao criadas sob demanda.\nend note\nnote bottom of Gerenciadores_Gerenciador_Eventos\nprocessar_evento chama tratar_evento do estado ativo.\nnotificar(tecla) existe, mas nao e chamado pelo loop atual.\nend note\n',
    desc='Singletons, gestão dos estados, despacho de entrada e dependências da renderização. O gerenciador de colisões é objeto por fase, não Singleton.')
structural('05-estados-menus','Estados | Telas, menus e identificadores',select('Estados::Menus','Estados::Menu','Estados::Tela','Estados::Navegacao')+['Estados::Estado','Interface::MenuControles'],
    notes='note bottom of Estados_Menus_Pause\nPause herda diretamente de Estado.\nPreferencias e controles sao modos internos desta tela.\nend note\nnote bottom of Estados_Menu_Botao\nNamespace real: Estados::Menu (singular).\nBotao e Textbox nao participam do fluxo atual.\nend note\n',
    desc='Hierarquia real das telas e seus membros, incluindo classes legadas. Ranking e Pause não são subclasses de Menu.')
structural('06-fases','Estados | Fases e coordenacao da partida',select('Estados::Fases')+['Estados::Estado','Listas::ListaEntidade','Gerenciadores::Gerenciador_Colisoes','Logica::Mundo','Logica::FimPasso','Logica::Simulacao','Logica::Sessao','Logica::ResultadoPartida','Logica::Eventos','Logica::Pontuacao','Audio::ObservadorSom','Interface::PainelPartida','Interface::CameraDupla'],
    notes='note bottom of Logica_Mundo\nContexto temporario: todas as referencias pertencem a Fase.\nNao possui nem destroi as listas e os servicos.\nend note\n',
    desc='Fase herda de Estado, mantém os objetos internos da partida, usa listas e um contexto temporário por referência para a simulação.')
structural('07-listas','Listas | Colecao encadeada e Iterator',select('Listas')+['Entidades::Entidade'],
    notes='note bottom of Listas_Lista_Elemento\nElemento e classe template privada aninhada.\nO unique_ptr interno possui o valor armazenado.\nQuando TE = Entidade, a lista possui a entidade.\nend note\n',
    desc='Lista<TL>, Elemento<TE>, Iterador e ListaEntidade; propriedade dos nós e das entidades, com operações completas.')
structural('08-logica-movimento-ia','Logica | Entrada, movimento e decisoes de IA',select('Logica::Teclas','Logica::Controle','Logica::MapeamentoEntrada','Logica::Velocidade','Logica::EstadoMovimento','Logica::RegrasMovimento','Logica::Alvo','Logica::AcaoArqueiro','Logica::EstadoArqueiro','Logica::DecisaoArqueiro','Logica::AcaoCorpo','Logica::EstadoCorpo','Logica::DecisaoCorpo','Logica::PosicaoObjetivo','Logica::OrientacaoObjetivo'),
    desc='Modelos e funções puras de comandos, salto, queda, movimento, orientação e inteligência artificial. Comandos é alias de std::array<Controle, 2>.')
structural('09-eventos-audio','Logica e Audio | Observer, pontuacao e efeitos',select('Logica::Evento','Logica::Notificacao','Logica::Observador','Logica::Eventos','Logica::Pontuacao','Audio'),
    desc='Observer ativo da simulação: o Subject publica fatos para Pontuacao e ObservadorSom. Efeitos também implementa Observador e recebe via serviço de áudio.')
structural('10-persistencia','Persistencia | Saves, validacao e snapshots',select('Persistencia::Serializador','Persistencia::Slots','Persistencia::ResumoSlot','Persistencia::ArquivoJson','Persistencia::DaoPartida','Persistencia::DaoJson','Persistencia::DaoTexto','Persistencia::DaoTextoFuncoes','Persistencia::Formato','Persistencia::SnapshotMundo','Persistencia::Aleatorio','Persistencia::Migracao')+['Logica::Mundo','Entidades::Entidade','Listas::ListaEntidade'],
    notes='note bottom of Persistencia_SnapshotMundo\nValida listas temporarias e somente depois troca o mundo.\nFalhas preservam o mundo atual e o motor aleatorio.\nend note\nnote bottom of Persistencia_Slots\nSingleton. Seleciona DaoJson ou DaoTexto pelo Formato;\na leitura e a escrita passam pelo DAO escolhido.\nend note\n',
    desc='Serializador com acesso friend, slots, resumo de saves, DAOs de partida (abstrato, JSON e texto) selecionados pelo formato, migração de formato e snapshot transacional. Json é alias de nlohmann::json.')
structural('11-ranking-strategy','Persistencia | Rankings e Strategy',select('Persistencia::Resultado','Persistencia::ResultadoPontos','Persistencia::CriterioResultado','Persistencia::CriterioPontos','Persistencia::CriterioTempo','Persistencia::RepositorioRanking','Persistencia::RepositorioPontos','Persistencia::ArquivoJson'),
    notes='note bottom of Persistencia_RepositorioRanking\nTempos: somente vitorias sem assistencia.\nClassifica usando CriterioTempo.\nend note\nnote bottom of Persistencia_RepositorioPontos\nPontos positivos: vitoria ou derrota, sem assistencia.\nConsulta recebe CriterioResultado por referencia.\nID da partida evita duplicacao.\nend note\n',
    desc='Duas estruturas de resultado, repositórios separados e políticas de ordenação por tempo e por pontos.')
structural('12-interface','Interface | Camera, painel, controles e acessibilidade',select('Interface'),
    desc='Câmera compartilhada ou dividida, painel de partida, remapeamento de controles, preferências, tema e tipografia.')
structural('13-recursos-animacao-fisica','Servicos | Recursos, animacao e fisica',select('Recursos','Animacao','Fisica'),
    desc='Catálogo de texturas e quadros, poses e corrida, geometria AABB, encaixe das plataformas e limites do mundo. Constantes de configuração e escala constam na documentação.')
structural('14-observers-legados','Observers | Teclado e classes preservadas',select('Observers')+['Gerenciadores::Gerenciador_Eventos','Gerenciadores::Gerenciador_Estados','Gerenciadores::Gerenciador_Grafico','Estados::Menus::Menu_Principal','Estados::Menus::Menu_Jogadores','Estados::Menus::Menu_Fase','Estados::Menus::Pause','Estados::Menus::Ranking'],
    notes='note as Legado\nHierarquia preservada, mas notificar nao e usado no loop atual.\nAs telas atuais encaminham eventos diretamente ao Estado ativo.\nOs antigos observers permanecem compiláveis, sem participarem do fluxo principal.\nObserver_Tecla tem metodos vazios.\nend note\n',
    desc='As associações declaradas dos observadores antigos são mostradas sem atribuir a eles o fluxo de entrada atual.')
structural('15-classes-completo','Zombies++ | Catalogo completo de membros e relacoes',full=True,
    desc='Prancha completa em grande formato: todos os tipos próprios, todos os membros declarados e relações. Use zoom; as vistas 02 a 14 são a versão de leitura.')

model_data={'project':'Zombies++','revision':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
    'files':[{ 'path':str(p.relative_to(ROOT)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in HEADERS+SOURCES],
    'types':MODEL,'relations':REL,'diagrams':DIAGRAMS,
    'scope':'Cabeçalhos e fontes C++ próprios; SFML, json.h de terceiros e testes não são classes do modelo de produção.'}
(OUT/'modelo-uml.json').write_text(json.dumps(model_data,ensure_ascii=False,indent=2))
(OUT/'diagramas.json').write_text(json.dumps(DIAGRAMS,ensure_ascii=False,indent=2))
real=[c for c in MODEL.values() if c['kind']!='module' and not c['local']]
counts={k:sum(c['kind']==k for c in real) for k in {'class','struct','enum'}}
print('Arquivos próprios:',len(HEADERS),'cabeçalhos +',len(SOURCES),'fontes')
print('Tipos de produção:',counts,'| módulos de funções:',sum(c['kind']=='module' for c in MODEL.values()))
print('Tipos locais:',[c['qualified'] for c in MODEL.values() if c['local']])
print('Vistas estruturais:',len(DIAGRAMS),'| relações:',len(REL))
