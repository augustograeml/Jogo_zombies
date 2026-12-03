# UML do Zombies++

Documentação da implementação existente, regenerada em 02/12/2026 (revisão `b89a06e`). Não é uma proposta de arquitetura futura.

O modelo foi construído a partir de **76 cabeçalhos e 63 arquivos `.cpp` próprios**: **64 classes, 26 structs e 10 enums**, incluindo tipos aninhados. Há ainda dois structs locais de implementação e 24 agrupamentos de funções livres, identificados como `<<module>>`. As declarações foram extraídas por árvore sintática; os fluxos e a propriedade de ponteiros foram conferidos nas implementações.

Esta atualização inclui `DaoPartida`, `DaoJson`, `DaoTexto`, `Formato` e as relações de seleção dos DAOs: `Slots` instancia os dois DAOs concretos e escolhe pelo `Formato`. O modelo, as fontes PlantUML, os SVGs, o visualizador, o projeto StarUML e a validação nativa foram regenerados a partir da revisão `b89a06e`. `validacao-staruml.json` registra, para essa mesma revisão, 126 tipos, 241 relações estruturais, 25 diagramas e nenhum erro de disposição.

## Como consultar

- **[Projeto StarUML editável](zombies-projeto.mdj)**: os 25 diagramas em formato nativo, com classes, atributos, operações, relações e elementos de comportamento editáveis. Validado no StarUML 7.1.1.
- **[Visualizador navegável](index.html)**: seleção de vista, ampliação, ajuste à tela, busca de tipos e catálogo de membros. Funciona sem conexão e inclui os SVGs no próprio HTML.
- **[PDF completo](uml-zombies-completo.zip)**: o PDF não fica solto no repositório. Ele vai dentro do pacote `uml-zombies-completo.zip`, em `output/pdf/uml-projeto-zombies.pdf` (ao lado de `docs/uml/`), e é regravado por `empacotar.py`. Contém explicação, índice, 25 diagramas vetoriais e referência dos tipos. As páginas dos diagramas têm tamanho adaptado para preservar a leitura ao ampliar.
- **[PlantUML](plantuml/)**: fontes editáveis, com os diagramas completos e separados por assunto.
- **[SVG](svg/)**: desenhos vetoriais independentes, adequados para inserir em documentos.
- **[Modelo estruturado](modelo-uml.json)**: atributos, operações, visibilidades, assinaturas, arquivos, linhas, heranças e relações. Inclui os hashes dos 139 arquivos analisados.

A vista **15-classes-completo** contém todos os tipos, membros e relações modelados em uma única prancha. Para leitura ou impressão por assunto, use as vistas **02 a 14**. Os nomes das classes são os nomes reais do código; os pacotes e as notas explicam o contexto.

### Abrir no StarUML

Abra `zombies-projeto.mdj` em **File → Open**. No **Model Explorer**, expanda **Estrutura — classes e namespaces** para encontrar os diagramas 01 a 15, ou **Comportamento e arquitetura** para os diagramas 16 a 25. Dê dois cliques em um diagrama para abri-lo. **View → Fit to Window** ajusta a prancha à janela; amplie para ler os membros.

O arquivo contém elementos UML nativos, sem imagens incorporadas e sem exigir extensão para abri-lo. As vistas compartilham os mesmos tipos do modelo: editar uma classe altera sua representação nas outras vistas. Os agrupamentos `<<module>>` representam funções livres, conforme a legenda. A formatação dos textos e rotas difere do PlantUML para se adaptar ao editor. Todos os 126 tipos têm vista própria nas 15 vistas de classes, porque os SVGs usados como geometria são regenerados junto com o modelo; a conversão é interrompida com erro (`erro-staruml.txt`) se alguma vista de classes sair sem elementos.

O StarUML foi instalado para o usuário atual e pode ser aberto pelo menu de aplicativos ou pelo comando `~/.local/bin/staruml`. A instalação oficial está em modo de avaliação; a licença do programa é separada deste projeto.

## Diagramas

| Nº | Vista | Conteúdo |
|---|---|---|
| 01 | Visão geral | Todos os tipos, agrupados por namespace; herança, composição e associação. |
| 02 | Personagens | Ente, Entidade, Personagem, Jogador, Inimigo, Zumbi, Arqueiro, Gigante, Projetil e estados internos. |
| 03 | Obstáculos | Obstaculo, Caixa, Coracao, Espinho, Neve, Musgo e interações. |
| 04 | Gerenciadores | Jogo, gráficos, eventos, estados, colisões e estatísticas. |
| 05 | Estados e menus | Estado, Menu, telas, classes de interface legadas e IDs de Tela. |
| 06 | Fases | Fase, Fase1, Fase2, ConstrutorCenario, Mundo e objetos da partida. |
| 07 | Listas | Lista<TL>, Elemento<TE>, Iterador, ListaEntidade e propriedade dos objetos. |
| 08 | Movimento e IA | Comandos, salto, queda, decisões do arqueiro e corpo a corpo, orientação de objetivos. |
| 09 | Eventos e áudio | Subject/Observer, notificações, pontuação, síntese, efeitos e preferências. |
| 10 | Persistência | Slots, `Formato`, DAOs JSON/TXT, resumos, serialização, migração e snapshots. |
| 11 | Rankings | Resultados, repositórios e Strategy de classificação. |
| 12 | Interface | Câmera, painel, controles, acessibilidade, tema e tipografia. |
| 13 | Recursos, animação e física | Catálogo, Quadros, poses, corrida, AABB, plataformas e limites. |
| 14 | Observadores de teclado | Classes preservadas e associações declaradas; notas sobre seu uso atual. |
| 15 | Classes completo | Prancha de todos os tipos, atributos, operações e relações. |
| 16 | Componentes | Módulos, SFML, JSON, recursos e arquivos locais. |
| 17 | Casos de uso | Novo jogo, partidas, salvamento, retomada, resultados, rankings e configuração. |
| 18 | Estados das telas | IDs reais, modos internos, pausa, nome, retomada e avanço cooperativo. |
| 19 | Sequência do loop | Entrada, estado ativo, execução, renderização e fechamento. |
| 20 | Atividade da simulação | Ordem de um passo e condições de vitória e derrota. |
| 21 | Sequência de persistência | Save e backup através do DAO selecionado, substituição de arquivo e retomada transacional. |
| 22 | Sequência do resultado | Nomes, rankings, deduplicação e próxima fase. |
| 23 | Estados do arqueiro | Patrulha, preparação, disparo e recarga. |
| 24 | Estados de corpo a corpo | Zumbi e gigante, com condições e contadores. |
| 25 | Checkpoint | Condições de gravação, recuperação e tentativa assistida. |

## Leitura da UML

- `+` público, `#` protegido, `-` privado.
- Nome/operação em itálico: abstrato. Sublinhado: `static`.
- Triângulo vazio apontando para a classe base: herança.
- Losango cheio junto ao proprietário: composição. A parte pertence ao objeto ou à estrutura que a destrói.
- Seta contínua: associação, em geral um ponteiro ou uma referência não proprietária.
- Seta tracejada: dependência de assinatura, chamada, criação ou acesso de serialização.
- `1`, `0..1`, `0..*`: cardinalidade da relação representada. Um campo que guarda uma lista tem cardinalidade `1` para a lista; sua quantidade de entidades é uma restrição separada.
- `<<struct>>`: struct C++. `<<module>>`: agrupamento visual de funções livres; esse nome **não corresponde a uma classe C++**. `<<local>>`: tipo auxiliar definido dentro de uma função. `<<legado>>`: classe preservada fora do fluxo principal atual.

Parâmetros padrão e inicializadores de atributos foram omitidos dos compartimentos para reduzir a largura. Assinaturas completas dos declaradores, incluindo defaults, estão no modelo JSON. Métodos herdados são mostrados na classe que os declara, sem copiá-los para todas as subclasses.

Os namespaces dos pacotes são agrupados no primeiro nível por legibilidade. O catálogo de tipos mostra os nomes completamente qualificados e as localizações de origem. Por exemplo, há diferença entre `Estados::Estado` e `Animacao::Estado`, entre `Entidades::Obstaculos::Caixa` e `Fisica::Caixa`, e entre `Audio::Preferencias` e `Interface::Preferencias`.

## Análise da arquitetura

`Jogo` inicializa os serviços compartilhados, cria as telas e mantém o loop principal. Os três gerenciadores centrais controlam a janela, o despacho de eventos e o estado ativo. O gerenciador de estados possui as telas e as destrói no encerramento. As fases são criadas sob demanda.

`Fase` coordena a partida e herda diretamente de `Estado`. Possui três listas de entidades, seu gerenciador de colisões, sessão, resultado, eventos, pontuação, observador de som, painel, câmera, checkpoint e motor aleatório. `Fase1` e `Fase2` selecionam recursos/mapas e implementam `executar()` chamando o comportamento comum.

`Logica::Mundo` é um contexto temporário, por referência, para os objetos que pertencem a `Fase`. `Logica::simular` trabalha com esse contexto, sem consultar a tela ativa ou a janela. Movimento e decisões de IA ficam em funções puras. A sessão usa passos fixos de 1/60 segundo; o desenho não avança a simulação nem a animação.

`Entidade` concentra estado físico, vida, invulnerabilidade, reação e recursos visuais. A hierarquia se divide entre personagens, obstáculos e projéteis. `Arqueiro` possui seus projéteis por valor em `std::vector<Projetil>`. As listas acadêmicas possuem os nós e as entidades armazenadas; referências de `Mundo`, da grade e do gerenciador de colisões não transferem essa propriedade.

`Gerenciador_Colisoes` configura suas três listas principais por referências no construtor, consulta uma grade espacial de obstáculos, resolve contatos com AABB e reconsulta candidatos depois de deslocamentos. As métricas são privadas e expostas por `estatisticas() const`. Somente a renderização é filtrada pela câmera; entidades e flechas continuam simulando fora da tela. Seus métodos `get_jogadores_vivos()` e `get_inimigos_vivos()` retornam o indicador **sem** jogadores/inimigos vivos, conforme a implementação. O diagrama de atividade apresenta o significado das condições, evitando interpretar o nome desses métodos literalmente.

Os saves preservam entidades, projéteis, animação, comportamento, proteção, sessão, resultado, pontos e estado do RNG. `Serializador` usa acesso `friend` para ler/restaurar o estado interno. A retomada valida listas temporárias antes da troca. `Slots` coordena três destinos, backups e recuperação explícita. A leitura e a escrita passam pelo `DaoPartida` escolhido pelo `Formato`: `DaoJson` delega a `ler_json`/`escrever_json`; `DaoTexto` grava `chave=valor` com cabeçalho versionado e a mesma escrita por `.tmp` e renomeação. `Slots` instancia os dois DAOs e, em `ler()`, tenta o formato alternativo quando o arquivo do formato atual não existe. A escrita usa `.tmp` e substituição do destino; saves existentes inválidos bloqueiam substituição silenciosa.

O resultado mantém a confirmação de nomes separada do registro do ranking. Vitórias sem assistência entram no ranking de tempo; pontos positivos sem assistência podem ser registrados mesmo após derrota. O ID da partida impede registros duplicados. Recuperar checkpoint marca a partida como assistida. A vitória na fase 1 em dupla cria a fase 2 em dupla, preservando os passos anteriores; outras vitórias vão para o ranking.

## Padrões de projeto observados

| Padrão | Participantes e comportamento |
|---|---|
| Singleton | Gerenciador_Grafico, Gerenciador_Eventos, Gerenciador_Estados e Slots; também há serviços de áudio/configuração compartilhados. Gerenciador_Colisoes é um objeto de cada Fase, não Singleton. |
| State | Estado é a base abstrata; menus/fases/telas implementam operações; Gerenciador_Estados delega ao estado ativo. |
| Observer | Eventos publica Notificacao para Pontuacao e ObservadorSom. Efeitos também implementa Observador, mas recebe pelo serviço de áudio. |
| Strategy | CriterioResultado define precede; CriterioPontos e CriterioTempo implementam as políticas usadas pelos repositórios. |
| Iterator | Lista<TL>::Iterador percorre nós sem expor a representação da lista ao cliente. Cada nó mantém seu valor com `std::unique_ptr`. |
| DAO | DaoPartida define `ler`/`salvar` como operações puras; DaoJson e DaoTexto implementam os formatos; Slots seleciona a implementação pelo `Formato`. |

## Detalhes que afetam a fidelidade

1. `Pause` e `Ranking` herdam diretamente de `Estado`, e não de `Menu`.
2. `Botao` pertence ao namespace **Estados::Menu**, no singular. Não foi conectado artificialmente ao menu atual. `Textbox` permanece no código, mas `Nome` usa `sf::String` e tratamento de `TextEntered`.
3. A hierarquia `Observers::Observer` é preservada, mas o loop atual chama diretamente `Estado::tratar_evento`. `notificar` não é chamado nesse caminho. As telas atuais não criam os antigos observers, e `Observer_Tecla` tem métodos vazios.
4. Os modos de seleção de slots, preferências e controles não recebem IDs adicionais em `Estados::Tela`.
5. `Continuar` recupera uma fase em andamento ou a tela `Nome` com resultado pendente. Uma partida finalizada com nomes já confirmados é recusada com mensagem de Novo Jogo.
6. Entrar em pausa interrompe a simulação mesmo se salvar falhar. Fechar a janela exige salvamento bem-sucedido.
7. A condição de derrota é verificada antes da vitória; a morte simultânea dos dois grupos resulta em derrota.
8. O gigante usa Patrulha, Preparando, Golpe e Recuperando; o estado Perseguindo é utilizado pelo zumbi.

## Constantes e aliases

`Logica::Comandos = std::array<Controle, 2>` e `Persistencia::Json = nlohmann::json` são aliases, não classes próprias.

Os namespaces `Recursos::Configuracao`, `Recursos::Escala` e `Persistencia::Pontuacao` concentram constantes, não objetos de domínio:

| Grupo | Valores principais extraídos do código |
|---|---|
| Configuração | 60 passos/s; aceleração 0,1; freio 0,2; freio gelo 0,02; aceleração gelo 0,07; velocidade máxima 4; gravidade 0,1; impulso 6; proteção 45 passos. |
| Animação e arqueiro | 27 quadros de corrida, 2 passos/quadro; preparação 30; recarga 100; alcance 650. |
| Escala | Bloco 50; humano 80; jogador 40 x 80; zumbi 48 x 88; arqueiro 38,4 x 84; gigante 88 x 140; projetil 24 x 5. |
| Pontuação | Zumbi 100; arqueiro 150; gigante 300; coração 25; conclusão 500; total máximo 1.000.000.000. |

## Escopo e rastreabilidade

O inventário inclui tipos próprios de produção, templates, classes aninhadas, enums e auxiliares locais. A biblioteca SFML, o cabeçalho distribuído de nlohmann::json e os testes são dependências/evidências externas ao modelo de classes de produção; seus milhares de tipos internos não foram expandidos. As dependências desenhadas cobrem estrutura, assinaturas e chamadas relevantes para os fluxos documentados; não pretendem representar cada chamada de função auxiliar do programa.

`modelo-uml.json` informa a revisão Git e os hashes do código analisado. `analise-estrutural.json` guarda a extração estrutural inicial feita pelo graphify. O projeto estava sem alterações no código de aplicação no início da análise; esta entrega acrescenta somente documentação e seus geradores.

## Regenerar

1. Disponibilize Python com `tree-sitter` e `tree-sitter-cpp`.
2. Execute `python3 docs/uml/gerar_uml.py` e `python3 docs/uml/gerar_fluxos.py`.
3. Renderize com PlantUML e Graphviz: `java -jar plantuml.jar -tsvg -o ../svg 'docs/uml/plantuml/*.puml'`. Sem o `dot` do Graphviz no `PATH`, o PlantUML recorre ao Smetana embutido, que renderiza as vistas 01–14 e 16–25 com pequenas diferenças de posicionamento, mas **não** consegue rotear a vista 15 (`Pshortestpath failed`, SVG substituído por uma mensagem de erro). A vista 15 exige o Graphviz e usa `linetype ortho`, a única configuração que manteve as 241 arestas. Nesta entrega, as vistas 01–14 e 16–25 foram renderizadas pelo Smetana e a 15 pelo Graphviz 2.42.4 (`dot` extraído de `.deb` em `/tmp`, sem instalação no sistema). Se a renderização terminar com erro, `empacotar.py` recusa o pacote.
4. Para reconstruir a documentação final, disponibilize `reportlab`, `svglib`, `pypdf` e execute `python3 docs/uml/empacotar.py`. Ele regrava também `output/pdf/uml-projeto-zombies.pdf` na raiz do repositório; esse PDF vai dentro do ZIP e a pasta `output/pdf` pode ser removida depois.

Para regenerar o projeto nativo, com os modelos JSON e SVGs atualizados, copie a pasta `staruml-extension` para `~/.config/StarUML/extensions/user/zombies-uml-converter` e execute, com caminhos absolutos:

```bash
~/.local/bin/staruml exec /caminho/docs/uml/zombies-projeto.mdj \
  -c zombies:convert -a /caminho/docs/uml/gerar_staruml.js
```

O conversor salva `zombies-projeto.mdj` e `validacao-staruml.json` ao lado do script; em caso de falha, grava `erro-staruml.txt`. A validação registra as contagens de tipos, membros, relações e diagramas, além dos erros de disposição encontrados pelo motor nativo. A extensão serve apenas para executar a conversão. O conversor lê a geometria dos SVGs tanto no formato do PlantUML 1.2026 (`data-qualified-name` e arestas por id `entNNNN`) quanto no formato antigo (`data-entity`), e interrompe a conversão se alguma vista de classes sair sem nenhum elemento.

As vistas comportamentais e as relações verificadas nas implementações precisam ser revisadas se os fluxos do jogo mudarem. A extração automática das declarações não substitui essa conferência.
