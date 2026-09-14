# Jogabilidade e controles

## Objetivo da fase

Escolha **Fase 1** ou **Fase 2** para uma partida avulsa, ou **Campanha** para
jogar as duas em sequência, tanto sozinho quanto em dupla. A campanha conserva
o tempo total e a condição competitiva/assistida ao avançar; vida e pontos começam
novamente na segunda fase. Os rankings continuam separados por fase e modalidade.

O HUD informa quantos inimigos continuam vivos. Quando restam até três, mostra
a direção do inimigo mais próximo de cada jogador, incluindo acima/abaixo.
A indicação considera cada jogador separadamente, inclusive em tela dividida.

Gigantes mostram vida e os estados de preparação, ataque e recuperação. Flechas
fora da câmera recebem indicação lateral quando a trajetória relativa ameaça
um jogador visível e não há terreno sólido no caminho. A câmera antecipa o
movimento, amortece pequenas mudanças verticais e suaviza a abertura da tela dividida.

## Cura e reanimação

Os corações exibem **+5** ou **+20**. O valor é definido pela posição no mapa e
permanece no save. Só são consumidos quando recuperam vida; a coleta efetiva vale
25 pontos, sem pontuar repetidamente quando o jogador já está com vida cheia.

Na dupla, aproxime-se até 100 unidades do aliado caído e segure **Interagir** por
3 segundos: **E** para J1 e **Ctrl direito** para J2, ou botão 2 do controle por
padrão. Soltar, afastar-se ou receber dano interrompe e zera o progresso.
Cada jogador pode ser reanimado duas vezes por fase, retornando com 5 de vida e
2 segundos de proteção. Após queda fatal, o corpo volta ao último apoio conhecido
para permitir o resgate. Se ambos morrerem, a partida termina normalmente.
O save conserva progresso, quantidade de reanimações e último apoio.

## Novo ranking

O ranking anterior foi zerado. Não há categorias nem seletores por versão.
Arquivos antigos não são importados de volta; partidas antigas continuam
carregáveis, mas não entram no novo ranking, inclusive ao avançar na campanha.
Os novos resultados continuam elegíveis após reiniciar o jogo. Um marcador
interno identifica a migração; ele não é uma categoria mostrada ao jogador.

## Movimento

O salto aceita comandos até 100 ms antes de aterrissar ou após deixar uma borda.
A janela é consumida no salto: não concede um segundo salto no ar. Seus contadores
fazem parte do save. O impulso e a gravidade permanecem iguais.

No musgo, a velocidade horizontal apoiada é limitada a 2,2 unidades por passo,
contra máximo normal de 4. Aceleração e frenagem continuam funcionando; o
personagem não sofre mais a divisão contínua de velocidade que o deixava quase parado.
A física do gelo continua com aceleração 0,07 e freio 0,02.

Inimigos apoiados verificam piso e paredes à frente antes de avançar. Arqueiros
só preparam tiros para alvos sem obstáculos sólidos na trajetória horizontal.
Essa percepção usa a grade existente e é recalculada a cada passo, sem congelar
inimigos distantes. Quedas durante saltos continuam sujeitas à física.

## Checkpoints

A cada nova região de 4000 unidades, o jogo procura uma oportunidade segura
para gravar um checkpoint. A verificação ocorre uma vez por segundo: todos os
jogadores precisam estar vivos, apoiados, na mesma região e longe de inimigos,
flechas e espinhos. Um aviso temporário confirma a gravação. Não há garantia
de checkpoint imediatamente ao cruzar a fronteira durante combate.

O snapshot completo do checkpoint acompanha o save do slot. Pausar e continuar
preservam a posição exata atual; fechar o jogo não perde o checkpoint já salvo.
Saves antigos continuam carregáveis e passam a ganhar checkpoints durante a partida.

Após a derrota, F2 na tela de nome recupera o último checkpoint, antes de confirmar
o resultado. A recuperação restaura entidades, itens e pontos daquele instante,
mas preserva o tempo gasto. A tentativa passa a ser assistida e não participa de
nenhum ranking. Isso impede acumular novamente recompensas para competir.
A condição assistida também acompanha a próxima fase da campanha solo ou dupla.

A pausa mostra região, último checkpoint e condição da tentativa. A tela de
Continuar resume fase, modalidade, campanha/avulsa, tempo, pontos e checkpoint
de cada slot. As regiões e os abrigos estão descritos em
`Design/cenario/regioes_fase1.txt` e `regioes_fase2.txt`. A auditoria verifica piso
e altura livre nesses abrigos; a gravação ainda depende da segurança durante a
partida e pode acontecer em outros locais seguros da mesma região.

Se a recuperação não puder ser gravada, o estado anterior é preservado e o erro
é mostrado. Checkpoints inválidos são rejeitados antes de substituir o mundo.

## Teclado e controles físicos

Durante a pausa, pressione C para abrir Controles. Use setas e Enter para escolher
uma ação, depois pressione a nova tecla. Esc cancela a captura ou volta à pausa.
Teclas já utilizadas por outra ação e Esc são recusadas. A última opção restaura
o padrão. As preferências ficam em `controles.json`, ignorado pelo Git.

Padrão solo: WASD, setas e espaço. Remapear J1 desabilita os atalhos extras do solo,
para que o novo mapeamento seja inequívoco. No modo dupla, J1 usa WASD e J2 usa setas.

Os controles físicos 1 e 2 comandam J1 e J2 por padrão; cada jogador pode escolher
outro dispositivo na tela Controles, sem compartilhar o mesmo dispositivo. O eixo
horizontal ou direcional move, o eixo vertical para baixo acelera a descida,
e um botão pula. O botão de pulo de cada controle pode ser escolhido na mesma tela.
A zona morta é de 25%. O botão de interação também é configurável.

Nos menus, use o direcional ou analógico, botão 1 para confirmar e botão 2 para
voltar. Botão 3 abre Controles, 4 abre Preferências, 5 alterna ranking de pontos,
6 recupera a cópia anterior no slot, 7 recupera checkpoint na tela de resultado
e 8 (Start) pausa/volta. Esses números são os índices apresentados pelo SFML;
a correspondência com símbolos do dispositivo varia conforme o fabricante.
Na tela de nome, o eixo horizontal escolhe uma letra, botão 1 insere, botão 2
apaga, Start confirma e botão 4 retorna ao menu.

## Estrutura e validação

A interface lê dispositivos e entrega `Logica::Comandos` por passo. Jogador e
simulação não consultam mais o teclado, permitindo reproduzir entradas em testes.
As listas próprias mantêm as entidades com `unique_ptr`; observadores usam
referências sem posse. Singleton e os padrões existentes permanecem.
`Recursos/balanceamento.h` centraliza limites de vida, cura, combate e reanimação,
também usados para validar os estados salvos.

`make test-logica` e `make test-integracao` incluem controles, comandos,
percepção de terreno e checkpoints, além das suítes anteriores. Os testes verificam
persistência, falhas de escrita, proteção dos rankings, navegação e combate.
O replay de combate compara 1200 passos com IA ativa nos quatro modos, salvando
e retomando em três momentos. Também verifica reanimação salva no meio e sua
interrupção por colisão real. O workflow `memoria.yml` executa esses testes e
a auditoria de evolução com ASan/UBSan e detecção de vazamentos. A supressão
`tests/lsan.supp` se restringe às alocações retidas pelo driver Mesa GLX; erros
de memória do código do jogo continuam reprovando a execução.

`make build/gameplay-visual` gera capturas do HUD, combate, pausa, controles,
campanha, seleção de jogadores, menu principal, slots e entrada de nome;
executá-lo grava imagens na pasta temporária `zombies-gameplay-visual`.

Os testes de controle físico usam entradas simuladas; uma sessão com hardware
real ainda é necessária para avaliar dispositivos específicos. A travessia integral
automatizada verifica navegabilidade; não substitui avaliação humana de dificuldade.
