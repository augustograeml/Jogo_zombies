#!/usr/bin/env python3
"""Gera o relatório final do Zombies++ no formato do modelo da disciplina.

Uso (na raiz do repositório):
    <python com python-docx e Pillow> output/relatorio/gerar_relatorio.py
    soffice --headless --convert-to pdf --outdir output/relatorio output/relatorio/Relatorio_Final_Zombies.docx
    <mesmo python> output/relatorio/verificar_relatorio.py

As figuras de UML (assets/fig3..fig7) são geradas por figuras_uml.py a partir do diagrama entregue em docs/uml.
"""
from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).resolve().parent
ASSETS = AQUI / 'assets'
DOCX = AQUI / 'Relatorio_Final_Zombies.docx'
FONTE = 'Times New Roman'
ESQ, CEN, JUS = AL.LEFT, AL.CENTER, AL.JUSTIFY


TAMANHO_ROTULO = 32


def fonte_rotulo():
    for nome in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
                 '/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf'):
        if Path(nome).exists():
            return ImageFont.truetype(nome, TAMANHO_ROTULO)
    return ImageFont.load_default()


def atualizar_catalogo_personagens():
    """Substitui o painel dos jogadores por sprites legíveis e amplia os rótulos.

    Os três painéis de inimigos e os painéis de objetos são preservados
    pixel a pixel a partir do catálogo já entregue; somente a faixa de
    rótulo de cada painel é redesenhada. Os sprites dos jogadores vêm da
    extração canônica usada pela apresentação.
    """
    catalogo = ASSETS / 'catalogo-personagens-objetos.png'
    sprites = AQUI.parent / 'slides' / 'assets'
    with Image.open(catalogo).convert('RGB') as base:
        imagem = base.copy()
    draw = ImageDraw.Draw(imagem)
    # Mesmos tons dos sete painéis originais, para o painel dos jogadores não destoar.
    fundo, borda = (37, 50, 44), (145, 167, 122)
    draw.rectangle((20, 20, 380, 560), fill=fundo, outline=borda, width=3)
    draw.rectangle((35, 70, 365, 490), fill=(230, 233, 223))
    draw.line((200, 88, 200, 465), fill=borda, width=2)
    fonte = fonte_rotulo()

    def colar(nome, caixa):
        sprite = Image.open(sprites / nome).convert('RGBA')
        max_w, max_h = caixa[2] - caixa[0], caixa[3] - caixa[1]
        escala = min(max_w / sprite.width, max_h / sprite.height)
        sprite = sprite.resize((max(1, int(sprite.width * escala)),
                                max(1, int(sprite.height * escala))), Image.Resampling.NEAREST)
        x = caixa[0] + (max_w - sprite.width) // 2
        y = caixa[1] + (max_h - sprite.height) // 2
        imagem.paste(sprite, (x, y), sprite)

    colar('sprite-j1.png', (52, 92, 183, 445))
    colar('sprite-j2.png', (217, 92, 348, 445))
    # Faixa de rótulo (y+470 a y+537) redesenhada nos oito painéis, com o rótulo ampliado e centralizado.
    paineis = (('Jogador 1', 'Jogador 2'), ('Zumbi',), ('Arqueiro',), ('Gigante',),
               ('Caixa',), ('Espinho',), ('Coração',), ('Plataforma',))
    for n, nomes in enumerate(paineis):
        x0, y0 = 20 + 400 * (n % 4), 20 + 600 * (n // 4)
        draw.rectangle((x0 + 3, y0 + 470, x0 + 357, y0 + 537), fill=fundo)
        for i, nome in enumerate(nomes):
            assert draw.textlength(nome, font=fonte) <= 354 / len(nomes), f'"{nome}" não cabe no painel'
            x = x0 + 3 + 354 * (i + 0.5) / len(nomes)
            draw.text((x, y0 + 504), nome, fill=(238, 240, 230), anchor='mm', font=fonte)
    imagem.save(catalogo)

# ---------------------------------------------------------------- conteúdo

RESUMO = ('A disciplina de Programação Avançada exige o desenvolvimento de um software, na forma de sistema de '
          'informação ou jogo, para o aprendizado de técnicas de programação orientada a objetos em C++, com '
          'introdução a técnicas de engenharia de software. Para tanto, desenvolveu-se o Zombies++, jogo de '
          'plataforma 2D no qual um ou dois jogadores percorrem duas fases, neutralizam três tipos de inimigos, '
          'entre eles um chefão, e desviam de obstáculos. Os requisitos foram levantados textualmente e em tabelas, '
          'e a modelagem foi feita com Diagrama de Classes e outros diagramas em Unified Modeling Language (UML). '
          'A implementação em C++ com a biblioteca SFML aplicou os conceitos usuais da orientação a objetos e '
          'conceitos avançados como classes abstratas, métodos virtuais puros, gabaritos, sobrecarga de operadores, '
          'Standard Template Library (STL), persistência em JSON e em texto e padrões de projeto. A versão entregue '
          'cumpre os dez requisitos previstos: menus gráficos, modo solo e cooperativo, duas fases, inimigos e '
          'obstáculos em quantidade aleatória, colisões com gravidade, ranking e salvamento da partida em dois '
          'formatos por meio do padrão de acesso a dados. A operação do jogo confirmou sua funcionalidade conforme '
          'os requisitos e o projeto, cumprindo o objetivo de aprendizado visado.')
ABSTRACT = ('The Advanced Programming course requires the development of a software product, either an information '
            'system or a game, to practice object-oriented programming techniques in C++, with an introduction to '
            'software engineering techniques. For this purpose, Zombies++ was developed, a 2D platform game in which '
            'one or two players traverse two stages, defeat three types of enemies, including a boss, and avoid '
            'obstacles. Requirements were gathered in text and tables, and the design was modeled with Class Diagrams '
            'and other Unified Modeling Language (UML) diagrams. The implementation in C++ with the SFML library '
            'applied the usual object-oriented concepts and advanced concepts such as abstract classes, pure virtual '
            'methods, templates, operator overloading, the Standard Template Library (STL), persistence in JSON and '
            'text, and design patterns. The delivered version fulfills all ten requirements: graphical menus, solo and '
            'cooperative modes, two stages, enemies and obstacles in random quantities, collision handling with '
            'gravity, ranking, and game saving in two formats through the data access object pattern. The operation '
            'of the game confirmed its functionality according to the requirements and the design, meeting the '
            'intended learning goal.')

INTRODUCAO = [
    'Este projeto se insere na disciplina de Programação Avançada do Programa de Pós-Graduação em Computação '
    'Aplicada da UTFPR, cujo plano de aula reserva parte da nota a um projeto final. O objetivo é ampliar a '
    'aplicação dos conceitos de orientação a objetos ensinados em classe - coesão, desacoplamento, encapsulamento e '
     'reutilização - em um software de complexidade suficiente para exigir requisitos, modelagem, implementação e '
    'testes.',
    'O objeto de estudo é o Zombies++, jogo de plataforma 2D em C++ acordado previamente com o professor. Nele, '
    'um ou dois jogadores percorrem cenários com plataformas, desviam de obstáculos e neutralizam zumbis de três '
    'tipos, entre eles um chefão, acumulando pontos que podem ser registrados em um ranking.',
    'O método seguiu o ciclo clássico de engenharia de software de forma simplificada: os requisitos foram '
    'levantados textualmente e em tabelas; o software foi modelado com Diagrama de Classes e outros diagramas em '
    'Unified Modeling Language (UML); a implementação foi feita em C++ [1] com a biblioteca gráfica SFML [2]; e '
    'os testes foram realizados pelo uso do software, complementados por suítes de testes de lógica e de integração.',
    'As seções seguintes apresentam, nesta ordem, a explicação do software do ponto de vista do usuário, o '
    'desenvolvimento na versão orientada a objetos, a tabela de conceitos utilizados e não utilizados, a discussão e '
    'as conclusões, a divisão do trabalho, os agradecimentos e as referências.',
]

EXPLICACAO = [
    'Ao ser iniciado, o Zombies++ apresenta um menu gráfico com as opções Novo Jogo, Continuar, Ranking e Sair, '
    'acionadas pelo teclado ou pelo mouse. Um novo jogo começa pela escolha entre um e dois jogadores e pela seleção '
    'da Fase 1 ou da Fase 2. A Fase 1 se passa em uma montanha de neve, de piso escorregadio, que exige mais precisão '
    'nos saltos; a Fase 2 se passa em um pântano, cujo piso limita a velocidade dos personagens.',
    'O jogador controla um personagem que anda, salta e neutraliza inimigos ao cair sobre eles; quanto maior a '
    'queda, maior o dano causado. No modo para dois jogadores, ambos jogam ao mesmo tempo na mesma tela: o primeiro '
    'usa as teclas W, A, S e D e o segundo usa as setas. A câmera acompanha os dois enquanto estão próximos e divide '
    'a tela quando se afastam. No modo de um jogador, qualquer um dos dois conjuntos de teclas pode ser usado.',
    'Há três tipos de inimigo, gerados em quantidade sorteada a cada partida. O Zumbi patrulha a região em que '
    'nasceu e persegue o jogador que se aproxima. O Arqueiro mantém a distância, avisa o disparo e lança um '
    'projétil, precisando recarregar entre um tiro e outro. O Gigante, que exerce o papel de chefão, tem cinco vezes '
    'mais vida que os demais, prepara o golpe antes de avançar sobre o jogador e fica vulnerável enquanto se '
    'recupera.',
    'Os objetos do cenário têm papéis distintos. Blocos de neve e de musgo servem de piso e alteram a movimentação, '
    'as caixas servem de apoio, os espinhos ferem quem os toca e os corações recuperam vida. O painel da partida '
    'mostra o tempo, as vidas, a pontuação e quantos inimigos ainda restam, além da direção do inimigo mais próximo. '
    'A partida é vencida quando todos os inimigos são neutralizados e perdida quando todos os jogadores perdem as '
    'vidas. A Figura 1 mostra uma partida em andamento.',
    'A tecla Esc pausa a partida, e a tela de pausa (Figura 2) reúne as demais opções. Nela, o jogador pode '
    'continuar, remapear os controles, ajustar preferências visuais e de áudio, salvar a partida e escolher o '
    'formato do salvamento entre JSON e TXT. A opção Continuar retoma uma partida guardada em um dos três slots '
    'disponíveis. Ao término, o jogador digita o nome e o resultado entra em dois rankings, um por tempo de '
    'conclusão e outro por pontuação.',
]

REQUISITOS = [
    ('Apresentar graficamente menu de opções aos usuários do Jogo, no qual pode-se escolher fases, ver colocação '
     '(ranking) de jogadores e demais opções pertinentes', '5',
     'menu principal, telas de jogadores e de fases, ranking, pausa e preferências.'),
    ('Permitir um ou dois jogadores com representação gráfica aos usuários do Jogo, sendo que no último caso os dois '
     'jogam de maneira concomitante', '5',
     'controles distintos para cada jogador e câmera compartilhada ou dividida.'),
    ('Disponibilizar ao menos duas fases que podem ser jogadas sequencialmente ou selecionadas via menu, nas quais '
     'jogadores tentam neutralizar inimigos e vice-versa', '5',
     'Fase 1 e Fase 2 escolhíveis no menu; no modo de dois jogadores, a vitória avança para a fase seguinte.'),
    ("Ter pelo menos três tipos distintos de inimigos, cada qual com sua representação gráfica, sendo que ao menos um "
     "lança projétil e um é um 'Chefão'", '15',
     'Zumbi, Arqueiro, que lança projétil, e Gigante, que exerce o papel de chefão, com sprites próprios.'),
    ('Ter em cada fase ao menos dois tipos de inimigos com número aleatório de instâncias (respeitando limites '
     'mínimos e máximos)', '10',
     'por fase, 25 a 30 Zumbis, 8 a 10 Arqueiros e 2 a 3 Gigantes.'),
    ('Ter três tipos de obstáculos, cada qual com sua representação gráfica, sendo que ao menos um causa dano ao '
     'jogador se colidirem', '10',
     'Neve, Musgo, Caixa, Espinho e Coração, cada um com sprite próprio; o Espinho causa dano.'),
    ('Ter em cada fase ao menos dois tipos de obstáculos com número aleatório de instâncias', '10',
     'por fase, 8 a 18 Espinhos, 15 a 30 Corações e 10 a 20 Caixas.'),
    ('Ter em cada fase um cenário de jogo constituído por obstáculos e plataformas sobre as quais há inimigos e '
     'sobre as quais os jogadores podem subir', '10',
     'mapas de 800 colunas com plataformas, obstáculos e inimigos sobre eles.'),
    ('Gerenciar colisões entre jogador, inimigos, projéteis e obstáculos, bem como aplicar efeito de gravidade no '
     'âmbito do jogo de plataforma 2D', '10',
     'gravidade, salto, queda e colisões entre jogadores, inimigos, projéteis e obstáculos.'),
    ('Permitir salvar nome e pontuação do usuário no ranking, bem como pausar, salvar e recuperar a jogada atual em '
     'pelo menos dois formatos diferentes (p. ex. TXT e JSON) por meio do padrão DAO', '20',
     'rankings de tempo e de pontos, pausa e partida salva e retomada em JSON e em TXT pelo padrão DAO.'),
]

DESENV_INTRO = ('A Tabela 1 lista os requisitos funcionais previstos na proposta, com os pesos atribuídos pelo '
                 'professor e a situação de cada um na versão entregue.')
DESENV_POS_TABELA = ('Os requisitos 5, 7 e 10 foram os que exigiram as maiores mudanças depois da proposta. As '
                     'quantidades de inimigos e de obstáculos passaram a ser sorteadas a cada partida a partir de '
                     'posições previamente validadas no mapa, dentro de faixas mínimas e máximas. O salvamento da '
                     'partida passou a contar com dois formatos por meio do padrão de acesso a dados.')

CLASSES = [
    'O projeto se organiza em pacotes por responsabilidade: Entidades reúne personagens, obstáculos e projéteis; '
    'Estados, as telas, os menus e as fases; Logica, a simulação; Gerenciadores, a janela, os eventos, os estados e '
    'as colisões; e Listas, Persistencia, Interface, Recursos, Animacao e Audio completam a estrutura. As Figuras 7 '
    'a 10 extraem do Diagrama de Classes as caixas das principais classes, com seus atributos e métodos. O modelo '
    'completo documenta 126 tipos e 241 relações em 25 diagramas, entre classes, componentes, casos de uso, estados, '
    'sequência e atividade, e acompanha a entrega.',
    'A classe abstrata Entidade reúne posição, velocidade, vida e desenho, e especializa-se em Personagem, '
    'Obstaculo e Projetil. De Personagem derivam Jogador e Inimigo (Figura 7), do qual herdam Zumbi, Arqueiro e '
    'Gigante (Figura 8). A classe Fase possui três listas de entidades e um gerenciador de colisões; Fase1 e Fase2 '
    'definem o mapa e o cenário de cada fase. As telas herdam de Estado, e o Gerenciador_Estados delega a execução e '
    'o tratamento de eventos ao estado ativo.',
    'As entidades são guardadas em uma lista encadeada escrita em gabarito (Figura 9): Lista guarda o ponteiro para '
    'o primeiro Elemento e o tamanho, cada Elemento mantém a entidade por ponteiro inteligente e aponta para o '
    'próximo, e o Iterador percorre a lista com os operadores ++, * e ==.',
]

RECURSOS = [
    'A simulação avança em passos fixos de 1/60 segundo, independentemente da taxa de desenho, o que torna a '
    'partida reproduzível quando retomada. Em cada passo, cada inimigo mantém uma referência ao jogador-alvo vivo e '
    'consulta o terreno e as colisões para decidir '
    'entre patrulhar, perseguir, preparar o ataque, atacar e se recuperar. A decisão é tomada por funções puras do '
    'pacote Logica, sem acesso à janela nem ao relógio. As colisões usam caixas envolventes alinhadas aos eixos, e '
    'uma grade espacial reduz as comparações às entidades próximas.',
    'A física do movimento aplica diretamente conceitos de física e de matemática: a cada passo, a gravidade soma '
    '0,1 unidade à velocidade vertical e o salto aplica um impulso de 6 unidades, o que permite estimar a altura do '
    'salto por v²/(2g); a aceleração de 0,1 unidade por passo, o atrito de 0,2 e o limite de velocidade de 4 '
    'unidades por passo controlam o deslocamento horizontal, com aceleração e atrito reduzidos a 0,07 e 0,02 no '
    'gelo; e a interseção de retângulos resolve os contatos entre personagens, projéteis e obstáculos.',
    'A persistência grava um retrato completo da partida: entidades, projéteis, pontuação e o estado do gerador '
    'aleatório. O arquivo é escrito em um destino temporário e só substitui o anterior depois de validado, e uma '
    'cópia de segurança guarda a última versão válida. No acesso ao arquivo, a interface abstrata DaoPartida tem '
    'uma implementação para JSON e outra para TXT, e a classe Slots escolhe entre elas conforme o formato '
    'selecionado (Figura 10). Os padrões de projeto empregados [3] são State, nas telas e nas fases; Observer, pelo '
    'qual a pontuação e o som reagem aos eventos da simulação; Strategy, no critério de ordenação dos rankings; '
    'Iterator, no percurso da lista encadeada; Singleton, nos gerenciadores; e o padrão de acesso a dados da '
    'persistência. O formato JSON é manipulado com a biblioteca JSON for Modern C++ [4].',
    'A decisão dos inimigos de corpo a corpo é implementada por estados e contadores da simulação. O Gigante alterna '
    'entre patrulha, preparação de 42 passos, golpe de 12 passos e recuperação de 60 passos, e só causa dano durante '
    'o golpe; o Zumbi usa a referência ao jogador para iniciar a perseguição quando ele entra em seu alcance.',
]

ALTERACOES = ('Em relação à proposta, o escopo foi mantido e ampliado. As duas fases e os três inimigos foram '
              'preservados; o Zumbi ganhou perseguição com percepção do terreno, o Arqueiro ganhou aviso de disparo e '
              'recarga, e o Gigante ganhou o ciclo de preparação, golpe e recuperação que caracteriza o chefão. Os '
              'mapas passaram a ter 40.000 unidades de largura. A câmera cooperativa, os pontos de recuperação '
              '(checkpoints), os dois rankings e os recursos de acessibilidade foram acrescentados. Para cumprir o '
              'requisito de dois formatos de salvamento, a persistência da partida foi reorganizada segundo o padrão '
              'de acesso a dados.')

CONCEITOS = [
    ('1', 'Elementares: classes, objetos, atributos e métodos; construtores e destrutores; divisão em .h e .cpp',
     'Sim', 'Todos os pacotes do projeto'),
    ('2', 'Relações: associação, agregação e composição', 'Sim',
     'Gerenciador_Colisoes e Logica::Mundo (agregação); Fase e suas listas (composição)'),
    ('3', 'Herança elementar e em diversos níveis', 'Sim',
     'Ente, Entidade, Personagem, Inimigo e Zumbi; Estado, Menu e Menu_Fase'),
    ('4', 'Herança múltipla', 'Não', '-'),
    ('5', 'Operador this; alocação dinâmica (new, delete e ponteiros inteligentes)', 'Sim', 'Lista, Fase e Jogo'),
    ('6', 'Gabaritos (templates) criados pelos autores', 'Sim', 'Lista<T> e Elemento<T>'),
    ('7', 'Tratamento de exceções', 'Sim', 'Persistencia e função principal'),
    ('8', 'Sobrecarga de construtores e de métodos', 'Sim', 'Gerenciador_Colisoes e ListaEntidade'),
    ('9', 'Sobrecarga de operadores', 'Sim', 'Iterador da lista (++, *, == e !=)'),
    ('10', 'Persistência de objetos em texto', 'Sim', 'DaoTexto e mapas das fases'),
    ('11', 'Persistência de objetos em JSON', 'Sim', 'DaoJson, rankings e preferências'),
    ('12', 'Persistência de objetos em binário', 'Não', '-'),
    ('13', 'Métodos virtuais; polimorfismo; métodos virtuais puros e classes abstratas', 'Sim',
     'Entidade, Personagem, Inimigo, Estado e DaoPartida'),
    ('14', 'Coesão e desacoplamento', 'Sim',
     'Logica sem dependência de janela; persistência isolada por DAO'),
    ('15', 'Levantamento de requisitos em tabela; Diagrama de Classes; outros diagramas UML', 'Sim',
     '25 diagramas: casos de uso, estados, sequência, atividade e componentes'),
    ('16', 'Biblioteca gráfica: funcionalidades elementares e avançadas', 'Sim',
     'SFML 2.6: janela, sprites, texto e áudio; câmera com duas vistas, eventos e joystick'),
    ('17', 'Interdisciplinaridade: conceitos de física e de matemática', 'Sim',
     'Gravidade, impulso, atrito e interseção de retângulos'),
    ('18', 'Namespaces; classes aninhadas; membros estáticos; classe String', 'Sim',
     'Os pacotes do projeto; Lista::Iterador e Inimigo::Tipo; Ente::pGG e Estado::pGE; std::string'),
    ('19', 'Standard Template Library (STL)', 'Sim',
     'vector, array, list, map, set, unordered_map, string, filesystem, random, memory, functional e algoritmos'),
    ('20', 'Conceito avançado: padrões de projeto; programação orientada a eventos', 'Sim',
     'State, Observer, Strategy, Iterator, Singleton e DAO; eventos do SFML e botões dos menus'),
    ('21', 'Conceito avançado: programação concorrente; API de comunicação em rede', 'Não', '-'),
]

JUSTIFICATIVAS = [
    ('1', 'Elementares',
     'Classes, objetos, atributos e métodos foram utilizados porque o jogo é composto por entidades e serviços com '
     'estado e comportamento próprios; a divisão em .h e .cpp separa a interface da implementação.'),
    ('2', 'Relações e herança',
     'Associação, agregação e composição foram utilizadas para distinguir o que referencia, o que reúne e o que '
     'possui cada objeto. A herança em vários níveis foi utilizada para fatorar o que personagens, obstáculos e '
     'telas têm em comum. A herança múltipla não foi utilizada porque a composição e as classes abstratas atendem ao '
     'projeto sem ambiguidade.'),
    ('3', 'Ponteiros, generalizações e exceções',
     'O operador this e a alocação dinâmica foram utilizados nas estruturas que guardam entidades polimórficas, com '
     'posse explícita por ponteiros inteligentes ou por liberação no destrutor. O gabarito Lista<T> foi criado para '
     'exercitar gabaritos, iteradores e posse de memória. Exceções foram utilizadas para tratar falhas de leitura e '
     'de validação dos arquivos salvos.'),
    ('4', 'Sobrecarga',
     'Construtores e métodos foram sobrecarregados para oferecer mais de uma forma de construir e de consultar um '
     'objeto. Operadores foram sobrecarregados no iterador da lista para percorrê-la com a sintaxe da STL.'),
    ('5', 'Persistência de objetos',
     'A persistência em texto e em JSON foi utilizada para atender ao requisito de dois formatos e para manter os '
     'arquivos legíveis e inspecionáveis. A persistência em binário não foi utilizada porque os formatos legíveis '
     'bastam e facilitam a recuperação de partidas.'),
    ('6', 'Virtualidade',
     'Métodos virtuais e virtuais puros foram utilizados para que telas, entidades e objetos de acesso a dados '
     'fossem tratados por contratos comuns. A simulação foi mantida sem dependência da janela e do relógio para '
     'preservar coesão e desacoplamento.'),
    ('7', 'Engenharia de software',
     'Os requisitos foram levantados em tabela e o projeto foi modelado em UML antes e ao longo da implementação. Os '
     'demais diagramas foram utilizados para documentar a navegação entre telas, a simulação, a persistência e o '
     'comportamento dos inimigos.'),
    ('8', 'Biblioteca gráfica e interdisciplinaridade',
     'A SFML foi utilizada para dar representação gráfica a menus, personagens e cenários; o tratamento de colisões '
     'e a câmera cooperativa foram implementados no projeto, com conceitos de física e de matemática aplicados às '
     'regras de movimento e de colisão.'),
    ('9', 'Organizadores, estáticos, String e STL',
     'Namespaces foram criados para agrupar o código por responsabilidade; classes aninhadas e membros estáticos '
     'foram utilizados onde um tipo ou serviço pertence ao escopo de uma única classe. Da STL, foram utilizados '
     'apenas os contêineres e algoritmos listados, conforme a necessidade de cada módulo.'),
    ('10', 'Uso de conceito avançado',
     'Padrões de projeto e programação orientada a eventos foram utilizados para manter o código coeso e '
     'desacoplado. Programação concorrente e comunicação em rede não foram utilizadas porque o jogo é local e roda '
     'em um único processo.'),
]

DISCUSSAO = [
    'O desenvolvimento do Zombies++ permitiu aplicar, em um software de porte médio, os conceitos de orientação a '
    'objetos estudados na disciplina. A separação em pacotes por responsabilidade, a simulação sem dependência da '
    'janela e a persistência isolada por uma interface de acesso a dados mantiveram a coesão e reduziram o '
    'acoplamento. As classes abstratas, o gabarito de lista encadeada e os padrões de projeto possibilitaram '
    'reutilizar o mesmo contrato para objetos de comportamentos diferentes.',
    'Os dez requisitos funcionais foram realizados, e a operação do jogo, acompanhada de suítes de testes de lógica '
    'e de integração, confirmou sua funcionalidade conforme os requisitos e o projeto. As maiores dificuldades '
    'foram conciliar a câmera cooperativa com mapas extensos, garantir que a retomada reproduzisse o sorteio da '
    'partida e substituir arquivos de salvamento sem perder dados válidos. Cada uma foi contornada, '
    'respectivamente, com passos fixos de simulação, com o retrato completo da partida e com a escrita em arquivo '
    'temporário seguida de validação.',
    'Como limitações, o Gigante exerce o papel de chefão sem uma arena dedicada, e o avanço automático da Fase 1 '
    'para a Fase 2 ocorre apenas no modo de dois jogadores; no modo de um jogador, a Fase 2 é escolhida no menu. Como '
    'continuação natural, restariam uma fase dedicada ao chefão e o avanço automático também no modo solo.',
]

PESSOAIS = ('O projeto mostrou na prática o valor da separação entre contrato e implementação: como a partida é '
            'gravada e lida por uma interface abstrata, a inclusão de um segundo formato de salvamento foi feita por '
            'uma nova implementação dessa interface, sem alterar a simulação nem as telas do jogo.')

DIVISAO = ('As atividades foram realizadas por Antonio Galvão Martins Neto, indicado na Tabela 4 pelo prenome.')
ATIVIDADES = [
    ('Levantamento e revisão dos requisitos', 'Antonio'),
    ('Diagrama de Classes e demais diagramas UML', 'Antonio'),
    ('Programação em C++', 'Antonio'),
    ('Implementação da lista encadeada em gabarito', 'Antonio'),
    ('Implementação da persistência (DAO, JSON e TXT)', 'Antonio'),
    ('Testes e revisão do código', 'Antonio'),
    ('Escrita e revisão do trabalho', 'Antonio'),
    ('Preparação da apresentação', 'Antonio'),
]

AGRADECIMENTOS = ('Agradece-se ao professor Robson R. Linhares pelas orientações e pelas regras que orientaram este '
                  'trabalho. Agradecem-se também os autores das bibliotecas SFML [2] e JSON for Modern C++ [4], '
                  'disponibilizadas livremente, e os créditos dos recursos visuais registrados no repositório do '
                  'projeto.')

REFERENCIAS = [
    '[1] DEITEL, H. M.; DEITEL, P. J. C++ Como Programar. 5. ed. Porto Alegre: Bookman, 2006.',
    '[2] GOMILA, L. SFML - Simple and Fast Multimedia Library. Disponível em: https://www.sfml-dev.org/. Acesso em: '
    '2 dez. 2026.',
    '[3] GAMMA, E.; HELM, R.; JOHNSON, R.; VLISSIDES, J. Design Patterns: Elements of Reusable Object-Oriented '
    'Software. Boston: Addison-Wesley, 1994.',
    '[4] NLOHMANN, N. JSON for Modern C++. Disponível em: https://github.com/nlohmann/json. Acesso em: 2 dez. 2026.',
]


def gerar_asset_objetos():
    """Monta uma prancha compacta dos objetos a partir dos assets canônicos da apresentação."""
    origem = AQUI.parent / 'slides' / 'assets'
    nomes = [('obj-neve.png', 'Neve'), ('obj-musgo.png', 'Musgo'),
             ('obj-caixa.png', 'Caixa'), ('obj-espinho.png', 'Espinho'),
             ('obj-coracao.png', 'Coração')]
    largura, altura, margem = 300, 300, 20
    prancha = Image.new('RGB', (len(nomes) * largura + (len(nomes) + 1) * margem, altura + 2 * margem), (31, 45, 40))
    draw = ImageDraw.Draw(prancha)
    fonte = fonte_rotulo()
    for i, (nome, rotulo) in enumerate(nomes):
        caminho = origem / nome
        with Image.open(caminho).convert('RGBA') as im:
            im.thumbnail((largura - 30, altura - 65), Image.Resampling.LANCZOS)
            x = margem + i * (largura + margem) + (largura - im.width) // 2
            y = margem + (altura - 55 - im.height) // 2
            prancha.paste(im, (x, y), im)
        caixa_x = margem + i * (largura + margem)
        draw.text((caixa_x + largura // 2, altura + margem - 25), rotulo,
                  fill=(245, 241, 226), anchor='mm', font=fonte)
    destino = ASSETS / 'objetos-relatorio.png'
    prancha.save(destino, dpi=(96, 96))
    return destino


gerar_asset_objetos()

# ---------------------------------------------------------------- documento

doc = Document()
atualizar_catalogo_personagens()


def fonte_tnr(rfonts):
    for atributo in list(rfonts.attrib):
        if 'Theme' in atributo:
            del rfonts.attrib[atributo]
    for chave in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rfonts.set(qn(chave), FONTE)


def rfonts_de(rpr):
    rf = rpr.find(qn('w:rFonts'))
    return rf if rf is not None else rpr.get_or_add_rFonts()


secao = doc.sections[0]
secao.page_width, secao.page_height = Cm(21), Cm(29.7)
secao.top_margin = secao.bottom_margin = Cm(2.5)
secao.left_margin = secao.right_margin = Cm(3.0)


def estilo(nome, tamanho, negrito=False, ali=None, recuo=None, antes=0.0, depois=0.0, manter=False):
    s = doc.styles.add_style(nome, WD_STYLE_TYPE.PARAGRAPH)
    fonte_tnr(rfonts_de(s.element.get_or_add_rPr()))
    s.font.size, s.font.bold = Pt(tamanho), negrito
    pf = s.paragraph_format
    pf.line_spacing, pf.space_before, pf.space_after = 1.0, Pt(antes), Pt(depois)
    pf.widow_control, pf.keep_with_next = True, manter
    if ali is not None:
        pf.alignment = ali
    if recuo is not None:
        pf.first_line_indent = recuo
    return s


UMA_LINHA = 12.0
normal = doc.styles['Normal']
fonte_tnr(rfonts_de(normal.element.get_or_add_rPr()))
normal.font.size = Pt(12)
estilo('Corpo', 12, ali=JUS, recuo=Cm(0), depois=12.0)
doc.styles['Corpo'].paragraph_format.line_spacing = 1.15
estilo('Titulo', 14, negrito=True, ali=CEN, depois=UMA_LINHA)
estilo('Autor', 12, ali=CEN)
estilo('Filiacao', 10, ali=CEN)
estilo('Resumo', 10, ali=JUS, depois=UMA_LINHA)
estilo('Secao', 12, negrito=True, ali=JUS, antes=0, depois=0, manter=True)
estilo('Subsecao', 12, negrito=True, ali=JUS, antes=0, depois=0, manter=True)
estilo('LegendaTabela', 12, ali=CEN, antes=0, depois=0, manter=True)
estilo('Tabela', 11, ali=ESQ)
estilo('TabelaTitulo', 11, negrito=True, ali=CEN)
estilo('Figura', 12, ali=CEN, antes=0, manter=True)
estilo('LegendaFigura', 12, ali=CEN, depois=0)
estilo('Espaco', 12)
estilo('Referencia', 12, ali=ESQ)
estilo('NumeroPagina', 10, ali=CEN)

# Times New Roman em todo o documento, inclusive nos estilos embutidos não utilizados.
for rf in doc.styles.element.iter(qn('w:rFonts')):
    fonte_tnr(rf)
padroes = doc.styles.element.find(qn('w:docDefaults')).find(qn('w:rPrDefault')).find(qn('w:rPr'))
fonte_tnr(rfonts_de(padroes))
idioma = padroes.find(qn('w:lang'))
if idioma is not None:
    for chave in ('w:val', 'w:eastAsia', 'w:brazil'):
        idioma.set(qn(chave), 'pt-BR')


def par(texto, nome='Corpo', partes=None):
    p = doc.add_paragraph(style=nome)
    if partes:
        for trecho, negrito in partes:
            p.add_run(trecho).bold = negrito
    else:
        p.add_run(texto)
    return p


def secao_(titulo):
    return doc.add_paragraph(titulo, style='Secao')


def tabela(legenda, cabecalho, linhas, larguras, centrados=(), junto=False):
    par(legenda, 'LegendaTabela')
    t = doc.add_table(rows=1, cols=len(cabecalho))
    t.style, t.alignment, t.autofit = doc.styles['Table Grid'], WD_TABLE_ALIGNMENT.CENTER, False
    for i, linha in enumerate([cabecalho] + list(linhas)):
        celulas = t.rows[0].cells if i == 0 else t.add_row().cells
        t.rows[i]._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
        for j, valor in enumerate(linha):
            celulas[j].width = Cm(larguras[j])
            p = celulas[j].paragraphs[0]
            p.style = doc.styles['TabelaTitulo' if i == 0 else 'Tabela']
            if i > 0 and j in centrados:
                p.alignment = CEN
            p.add_run(str(valor))
            if junto and i < len(linhas):
                p.paragraph_format.keep_with_next = True
    for j, largura in enumerate(larguras):
        t.columns[j].width = Cm(largura)
    t.rows[0]._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
    par('', 'Espaco')
    return t


def figura(caminho, legenda, largura_maxima=16.0):
    with Image.open(caminho) as im:
        dpi = im.info.get('dpi', (96, 96))[0] or 96
        natural = im.width / dpi * 2.54
    p = doc.add_paragraph(style='Figura')
    p.add_run().add_picture(str(caminho), width=Cm(min(largura_maxima, natural)))
    par(legenda, 'LegendaFigura')


def figuras_lado_a_lado(figuras):
    """Figuras em duas colunas (permitido pelo modelo), cada uma com a legenda abaixo, sem bordas."""
    t = doc.add_table(rows=2, cols=len(figuras))
    t.alignment, t.autofit = WD_TABLE_ALIGNMENT.CENTER, False
    for linha in t.rows:
        linha._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
    for j, (caminho, legenda, largura) in enumerate(figuras):
        for i in (0, 1):
            t.cell(i, j).width = Cm(largura)
        t.columns[j].width = Cm(largura)
        p = t.cell(0, j).paragraphs[0]
        p.style, p.paragraph_format.space_before, p.paragraph_format.keep_with_next = doc.styles['Figura'], Pt(UMA_LINHA), True
        p.add_run().add_picture(str(caminho), width=Cm(largura))
        with Image.open(caminho) as im:
            assert largura <= im.width / 96 * 2.54 + 0.01, f'{caminho.name}: ampliada além do tamanho natural'
        c = t.cell(1, j).paragraphs[0]
        c.style = doc.styles['LegendaFigura']
        c.add_run(legenda)
    par('', 'Espaco')


# cabeçalho
par('ZOMBIES++: JOGO DE PLATAFORMA 2D EM C++ ORIENTADO A OBJETOS', 'Titulo')
par('Antonio Galvão Martins Neto', 'Autor')
par('', 'Espaco')
for linha in ('antoniogalvaoneto@alunos.utfpr.edu.br',
              'Programação Avançada - Prof. Dr. Robson R. Linhares',
              'Departamento Acadêmico de Informática - DAINF - Campus de Curitiba',
              'Programa de Pós-Graduação em Computação Aplicada - PPGCA',
              'Universidade Tecnológica Federal do Paraná - UTFPR',
              'Avenida Sete de Setembro, 3165 - Curitiba/PR, Brasil - CEP 80230-901'):
    par(linha, 'Filiacao')
for _ in range(3):
    par('', 'Espaco')
par('', 'Resumo', partes=[('Resumo - ', True), (RESUMO, False)])
par('', 'Resumo', partes=[('Palavras-chave: ', True), ('Jogo de Plataforma, Programação Orientada a Objetos em C++, SFML, Padrões de Projeto', False)])
par('', 'Resumo', partes=[('Abstract - ', True), (ABSTRACT, False)])
par('', 'Resumo', partes=[('Key-words: ', True), ('Platform Game, Object-Oriented Programming in C++, SFML, Design Patterns', False)])

# INTRODUÇÃO
secao_('INTRODUÇÃO')
for texto in INTRODUCAO:
    par(texto)

# EXPLICAÇÃO DO SOFTWARE
secao_('EXPLICAÇÃO DO SOFTWARE')
par(EXPLICACAO[0])
par(EXPLICACAO[1])
par(EXPLICACAO[2])
figuras_lado_a_lado([(ASSETS / 'fase-verificada.png', 'Figura 1. Partida em andamento.', 7.4),
                      (ASSETS / 'pausa-verificada.png', 'Figura 2. Tela de pausa, com salvamento e escolha do formato.', 7.4)])
figura(ASSETS / 'catalogo-personagens-objetos.png',
       'Figura 3. Personagens do jogo: jogadores, Zumbi, Arqueiro e Gigante.', 16.0)
par(EXPLICACAO[3])
figura(ASSETS / 'objetos-relatorio.png',
       'Figura 4. Objetos e obstáculos: neve, musgo, caixa, espinho e coração.', 16.0)
par(EXPLICACAO[4])
figuras_lado_a_lado([(ASSETS / 'fase-distante.png', 'Figura 5. Fase 1: cenário de neve.', 7.4),
                      (ASSETS / 'fase2-distante.png', 'Figura 6. Fase 2: cenário de pântano.', 7.4)])

# DESENVOLVIMENTO
secao_('DESENVOLVIMENTO DO SOFTWARE NA VERSÃO ORIENTADA A OBJETOS')
doc.add_paragraph('Requisitos funcionais', style='Subsecao')
par(DESENV_INTRO)
tabela('Tabela 1. Lista de Requisitos de um Jogo e suas Situações.', ['N.', 'Requisitos Funcionais', 'Peso atribuído', 'Situação'],
        [(str(n), req, peso, 'Requisito previsto inicialmente e realizado - ' + ev) for n, (req, peso, ev) in enumerate(REQUISITOS, 1)],
       [0.8, 7.0, 2.1, 6.1], centrados=(0, 2))
par(DESENV_POS_TABELA)

doc.add_paragraph('Classes e relações', style='Subsecao')
par(CLASSES[0])
par(CLASSES[1])
par(CLASSES[2])

doc.add_paragraph('Recursos técnicos empregados', style='Subsecao')
par(RECURSOS[0])
par(RECURSOS[1])
# As figuras vêm depois de citadas no texto, em ordem, para não deixarem meia página em branco.
figura(ASSETS / 'fig3-hierarquia.png',
       'Figura 7. Classes da hierarquia de entidades (Ente, Entidade, Personagem e Jogador) no Diagrama de Classes do projeto.', 16.0)
par(RECURSOS[2])
par(RECURSOS[3])
figura(ASSETS / 'fig4-inimigos.png',
       'Figura 8. Classes dos inimigos (Inimigo, Zumbi, Arqueiro e Gigante) no Diagrama de Classes do projeto.', 14.0)
figura(ASSETS / 'fig5-listas.png',
       'Figura 9. Lista encadeada em gabarito (Lista, Elemento e Iterador) no Diagrama de Classes do projeto.', 16.0)
figura(ASSETS / 'fig6-dao.png',
       'Figura 10. Persistência da partida (DaoPartida, DaoJson, DaoTexto e Slots) no Diagrama de Classes do projeto.', 10.4)
doc.add_paragraph('Alterações em relação à proposta', style='Subsecao')
par(ALTERACOES)

# CONCEITOS
secao_('TABELA DE CONCEITOS UTILIZADOS E NÃO UTILIZADOS')
par('A Tabela 2 lista os conceitos utilizados e não utilizados no projeto, e a Tabela 3 justifica o uso ou o não uso de cada grupo.')
tabela('Tabela 2. Lista de Conceitos Utilizados e Não Utilizados no Projeto.', ['N.', 'Conceitos', 'Uso', 'Onde'],
       CONCEITOS, [0.8, 7.4, 1.2, 6.6], centrados=(0, 2))
tabela('Tabela 3. Lista de Justificativas para Conceitos Utilizados e Não Utilizados no Trabalho.',
       ['No.', 'Conceitos', 'Situação'], JUSTIFICATIVAS, [1.2, 3.8, 11.0], centrados=(0,))

# DISCUSSÃO
secao_('DISCUSSÃO E CONCLUSÕES')
for texto in DISCUSSAO:
    par(texto)
secao_('CONSIDERAÇÕES PESSOAIS')
par(PESSOAIS)

# DIVISÃO DO TRABALHO
secao_('DIVISÃO DO TRABALHO')
par(DIVISAO)
tabela('Tabela 4. Lista de Atividades e Responsáveis.', ['Atividades', 'Responsáveis'], ATIVIDADES, [8.0, 8.0], junto=True)

# AGRADECIMENTOS E REFERÊNCIAS
secao_('AGRADECIMENTOS')
par(AGRADECIMENTOS)
secao_('REFERÊNCIAS')
for ref in REFERENCIAS:
    par(ref, 'Referencia')

# numeração de página
rodape = secao.footer.paragraphs[0]
rodape.style = doc.styles['NumeroPagina']
campo = OxmlElement('w:fldSimple')
campo.set(qn('w:instr'), 'PAGE')
run = OxmlElement('w:r')
texto = OxmlElement('w:t')
texto.text = '1'
run.append(texto)
campo.append(run)
rodape._p.append(campo)

doc.core_properties.title = 'Zombies++: Jogo de plataforma 2D em C++ orientado a objetos'
doc.core_properties.author = 'Antonio Galvão Martins Neto'
doc.core_properties.subject = 'Relatório final de Programação Avançada'
doc.core_properties.language = 'pt-BR'
doc.save(DOCX)
print(DOCX)
print('palavras do resumo:', len(RESUMO.split()), '| do abstract:', len(ABSTRACT.split()))
