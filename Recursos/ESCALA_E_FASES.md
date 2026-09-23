# Escala, percursos e camera

## Unidade e representacao

O tile continua com 50 unidades. A referencia humana tem 80 unidades (1,6 tiles).
`Recursos/escala.h` centraliza os tamanhos de novas entidades.

| Entidade | Caixa fisica (largura × altura) |
|---|---:|
| Jogador 1 e Luigi | 40 × 80 |
| Zumbi comum | 48 × 88 |
| Arqueiro | 38,4 × 84 |
| Gigante | 88 × 140 |
| Caixa | aproximadamente 38,7 × 38,4 |
| Espinhos | aproximadamente 28 × 36 |
| Cura | aproximadamente 40 × 36 |
| Flecha | 24 × 5 |

Personagens usam o recorte visivel dos quadros existentes, escala uniforme e
alinhamento pelos pes. A caixa cobre o tronco e a altura; maos, armas e poses
podem ultrapassar sua largura. Os efeitos de inclinacao permanecem, mas as poses
nao comprimem/esticam os eixos separadamente. Objetos estaticos recebem recorte
alpha, dimensoes proporcionais e uma caixa correspondente ao recorte.

Marcadores do mapa representam a celula acima do apoio. O construtor centraliza
cada entidade nessa celula e assenta seus pes em sua borda inferior, mesmo para
o gigante. `1` e `2` agora definem os pontos iniciais. A cura e um sensor: coleta
sem empurrar personagens ou bloquear flechas. Pisoes, contato e projeteis usam as
novas caixas; as flechas partem da altura do arco e do lado de disparo.

Saves existentes mantem suas dimensoes, coordenadas e estados serializados.
Nao ha migracao destrutiva de partidas para o mapa novo. Novas partidas usam as
novas dimensoes/mapas; ao carregar, os limites sao derivados do terreno salvo.
Nenhuma arte foi substituida ou apagada nesta etapa.

## Base fisica do desenho

A simulacao continua a 60 passos/s, aceleracao horizontal 0,1, velocidade maxima
4, impulso vertical 6 e gravidade 0,1 por passo. Neve usa freio 0,02 e aceleracao/reversao 0,07;
no musgo a velocidade apoiada e limitada a 2,2, preservando aceleracao e frenagem.
A velocidade de 0,2 abaixo continua como caso conservador para provar alcance.

Simulando a propria funcao `Logica::mover`:

| Saida | Altura maxima | Alcance ao aterrissar 100 unidades acima |
|---|---:|---:|
| Lenta, 0,2 | 183 | 337,7 |
| Velocidade 4 | 183 | 408 |

As ligacoes verificadas limitam a subida a 100 (55% da altura maxima) e o
deslocamento de lancamento/aterrissagem a 250 (74% do alcance lento). Os vaos
principais medem 100 e os patamares principais 350–800 unidades, com uma area
inicial de 700. O teste busca trajetorias reais, com aceleracao e frenagem,
usando o resolvedor do jogo, caixas e espinhos ativos. Nao basta comparar centros.

## Fases curtas

Cada fase termina depois de cinco regioes e ocupa 20800 unidades de largura,
cerca de 48% menos que a versao longa. Restam 35 patamares principais por fase
(antes 69), 1548 tiles de terreno, 17 inimigos (12 comuns, 4 arqueiros e 1
gigante), 17 curas, 10 espinhos e 10 caixas. Os mapas conservam o percurso e a
geometria das cinco primeiras regioes; as definicoes de regiao acompanham o
novo limite.

A montanha ainda alterna subidas, cristas e descidas; o pantano conserva suas
bacias e ruinas. Os parametros de movimento nao mudam nesta variante. O objetivo
continua eliminar os inimigos. Os limites vem do terreno salvo; partidas antigas
preservam seu mapa, entidades e dimensoes.

## Camera e background

A causa da faixa preta era o desenho de um retangulo fixo usado tambem como
limite de camera. Agora `desenhar_cenario` desenha a textura original para cada
view, com escala uniforme **cover**, centralizada na camera. O excesso e
recortado pela viewport. Nao depende de tamanho/posicao do level e nao usa uma
cor de preenchimento para disfarcar falta de imagem.

Os limites preferenciais da camera vem do terreno. Uma margem de enquadramento
prioriza mostrar o corpo inteiro e permite sair suavemente desses limites.
Compartilhamento, histerese e orientacoes da camera dupla sao preservados.
As barras de enquadramento fora da area de gameplay em janelas nao quadradas
continuam intencionais; nao sao falta de background dentro de uma viewport.

## Validacao reproduzivel

- `make clean` e `make -j4`.
- `make test-logica`.
- `ALSOFT_DRIVERS=null xvfb-run -a make test-integracao`.
- `make build/mundo-visual` e `ALSOFT_DRIVERS=null xvfb-run -a ./build/mundo-visual`.

`escala-mundo`, incluido em `test-integracao`, verifica proporcoes, save/load,
coleta sem deslocamento, pisoes nos tres inimigos, spawns sem sobreposicao,
um gigante por fase e acesso aos patamares elevados, do inicio ao fim curto.
Os saltos devem chegar sem dano, em solo e com dois jogadores lado a lado.
A base inferior e uma area de recuperacao, nao uma plataforma obrigatoria de
aterrissagem em cada ligacao. A prova de alcance isola a IA dos inimigos; os
ensaios de combate e as suites de comportamento cobrem os encontros separadamente.

`apresentacao` compara pixels de um background de referencia em todas as
viewports, inclusive muito acima/abaixo/lateralmente fora do level. `camera`
verifica enquadramento do corpo no topo e continuidade ao atravessar a borda.
`mundo-visual` abre SFML real, captura ambas as fases em solo/dupla, inicio,
meio, arena, separacoes horizontal/vertical, altura extrema e resolucoes
1024×1024, 1280×720 e 720×1280. Tambem gera duas comparacoes de escala.
As capturas ficam em `/tmp/zombies-mundo-visual` e o desenho nao pode alterar o save.

`percurso-continuo`, tambem incluido na integracao, percorre cada fase inteira
em uma unica execucao, em solo e dupla, sem reposicionar os jogadores entre
patamares. Injeta somente controles e visita os patamares principais e desvios
elevados, sem dano. Mantem caixas e espinhos; isola a IA e desativa curas para
nao mascarar dano. Complementa a prova de saltos isolados com a sequencia
completa. Use `ZOMBIES_CAPTURAR_PERCURSO=1` ao executar `build/percurso-continuo`
para gerar capturas de inicio, meio e fim na pasta temporaria
`zombies-percurso-continuo`.

A validacao jogavel e automatizada por trajetorias e encontros; nao representa
uma partida manual continua de ponta a ponta. As capturas foram inspecionadas
visualmente. Os testes nao avaliam subjetivamente o ritmo/dificuldade como um
playtest humano, mas protegem alcance, espaco, colisoes, persistencia e cobertura.

## Limites desta variante

Os mapas desta branch foram encurtados. As expectativas de largura, plataformas,
terreno e inimigos em `tests/escala_mundo.cpp` foram ajustadas para os novos
mapas. A suite nao foi executada nesta alteracao.

As regras atuais de checkpoints, salto, controles e IA estao em [JOGABILIDADE.md](JOGABILIDADE.md).
