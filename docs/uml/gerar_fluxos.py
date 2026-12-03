#!/usr/bin/env python3
"""Vistas comportamentais verificadas nas implementações C++ indicadas."""
from pathlib import Path
import json

OUT=Path(__file__).resolve().parent
SRC=OUT/'plantuml'
MANIFEST=[d for d in json.loads((OUT/'diagramas.json').read_text()) if d['kind']=='classes']
STYLE='''@startuml
skinparam backgroundColor #FFFFFF
skinparam shadowing false
skinparam defaultFontName DejaVu Sans
skinparam defaultFontSize 14
skinparam ArrowColor #526278
skinparam roundcorner 5
skinparam sequenceMessageAlign center
skinparam sequenceParticipantBackgroundColor #E8EEF6
skinparam sequenceLifeLineBorderColor #9DA9B8
skinparam activityBackgroundColor #E8EEF6
skinparam activityBorderColor #526278
skinparam stateBackgroundColor #E8EEF6
skinparam stateBorderColor #526278
'''

def diagram(id,title,kind,description,sources,body):
    (SRC/f'{id}.puml').write_text(STYLE+'title '+title+'\n'+body+'\n@enduml\n')
    MANIFEST.append(dict(id=id,title=title,kind=kind,description=description,sources=sources,types=[]))

diagram('16-componentes','Zombies++ | Componentes e dependencias','componentes',
 'Visão dos módulos da aplicação, bibliotecas externas, mapas, assets e arquivos persistidos.',
 ['jogo.h','src/jogo.cpp','Logica/mundo.h','src/fase.cpp','src/mundo_salvo.cpp','makefile'],
 r'''
left to right direction
component "Aplicacao\nmain / Jogo" as App
component "Gerenciadores\nGraficos / Eventos / Estados" as Ger
component "Estados\nMenus / Fases / ConstrutorCenario" as Est
component "Entidades\nPersonagens / Obstaculos / Projetil" as Ent
component "Listas\nLista<T> / Iterator" as List
component "Logica\nSimulacao / Sessao / Eventos / IA" as Log
component "Fisica\nAABB / grade de colisoes" as Fis
component "Persistencia\nSlots / Serializador / Rankings" as Pers
component "Interface\nCamera / Painel / Controles / Tema" as UI
component "Recursos e Animacao\nCatalogo / Corrida / Poses" as Rec
component "Audio\nObserver / Sintese / Efeitos" as Aud
component "SFML 2.x\nGraphics / Window / System / Audio" as SFML <<external>>
component "nlohmann::json\nEstados/Fases/json.h" as JSON <<external>>
folder "Design/\nImagens, fontes e mapas TXT" as Assets
artifact "partida*.json / partida*.txt + .bak\nranking*.json\npreferencias.json / interface.json / controles.json" as Disk
App ..> Ger
App ..> Est : cria telas
Ger ..> Est : executar / tratar_evento
Ger ..> SFML
Est ..> Log : passo de simulacao
Est ..> Ent : construir / renderizar
Est ..> Pers : saves e resultados
Est ..> UI
Est ..> Rec
Log ..> Ent : perceber / executar
Log ..> List : iterar
Log ..> Fis : via Gerenciador_Colisoes
Log ..> Aud : publicacao de eventos
Ent ..> Rec
Ent ..> SFML
Pers ..> Ent : serializar estado
Pers ..> JSON
Pers ..> Disk : ler / substituir arquivo
Rec ..> Assets
Rec ..> SFML
UI ..> Pers : preferencias / recordes
UI ..> SFML
Aud ..> SFML
Aud ..> Pers : preferencias
note bottom of Disk
Armazenamento local em arquivos.
Nao ha servidor ou banco de dados no projeto.
end note''')

diagram('17-casos-de-uso','Zombies++ | Casos de uso','casos de uso',
 'Ações disponíveis aos participantes, incluindo salvamento, retomada, controles, acessibilidade e recuperação após derrota.',
 ['src/menu_principal.cpp','src/menu_fase.cpp','src/pause.cpp','src/nome.cpp','src/Ranking.cpp','Recursos/JOGABILIDADE.md'],
 r'''
left to right direction
actor "Jogador\n1 ou 2 participantes locais" as Player
rectangle "Zombies++" {
 usecase "Iniciar novo jogo" as Novo
 usecase "Escolher slot de destino" as Slot
 usecase "Escolher solo / dupla e fase" as Modo
 usecase "Jogar fase" as Jogar
 usecase "Mover, pular e combater" as Mover
 usecase "Coletar coracoes" as Coleta
 usecase "Pausar / continuar" as Pause
 usecase "Salvar partida" as Save
 usecase "Continuar partida salva" as Load
 usecase "Recuperar copia anterior do slot" as Backup
 usecase "Confirmar nomes no resultado" as Nomes
 usecase "Recuperar checkpoint apos derrota" as Checkpoint
 usecase "Consultar rankings de tempo / pontos" as Ranking
 usecase "Configurar audio e acessibilidade" as Config
 usecase "Remapear teclado / controle" as Keys
 usecase "Sair do jogo" as Sair
}
Player --> Novo
Player --> Jogar
Player --> Pause
Player --> Save
Player --> Load
Player --> Backup
Player --> Nomes
Player --> Ranking
Player --> Config
Player --> Keys
Player --> Sair
Novo ..> Slot : <<include>>
Novo ..> Modo : <<include>>
Jogar ..> Mover : <<include>>
Coleta ..> Jogar : <<extend>>\n[coracao encontrado]
Checkpoint ..> Nomes : <<extend>>\n[derrota / F2 / checkpoint valido]
Pause ..> Save : <<include>>\n[entrada na pausa]
note bottom of Checkpoint
Disponivel antes de confirmar nomes.
Recuperacao marca a tentativa como assistida:
fica fora dos rankings.
end note
note bottom of Save
Tambem ocorre ao fechar a janela, criar a fase,
concluir resultado e gravar novo checkpoint.
end note''')

diagram('18-estados-telas','Estados | Navegacao entre telas','estados',
 'IDs reais de Estados::Tela; modos internos dos menus; pausa, retomada, resultado e avanço cooperativo.',
 ['Estados/identificador.h','src/gerenciador_estados.cpp','src/menu_principal.cpp','src/menu_jogadores.cpp','src/menu_fase.cpp','src/fase.cpp','src/nome.cpp','src/pause.cpp'],
 r'''
state "Principal [0]" as Principal {
 state "Opcoes do menu" as Opcoes
 state "Destino de novo jogo\nmodo interno, sem novo ID" as Destino
 state "Continuar: selecao de slot\nmodo interno, sem novo ID" as Continuar
 Opcoes --> Destino : Novo Jogo
 Opcoes --> Continuar : Continuar
 Destino --> Opcoes : Esc
 Continuar --> Opcoes : Esc
}
state "Jogadores [1]" as Jogadores
state "FasesSolo [2]" as Solo
state "FasesDupla [3]" as Dupla
state "Fase ativa\nagrupamento dos IDs 6 a 9" as Partida {
 state "Fase1Solo [6]" as F1S
 state "Fase1Dupla [7]" as F1D
 state "Fase2Solo [8]" as F2S
 state "Fase2Dupla [9]" as F2D
}
state "Pausa [5]" as Pausa {
 state "Menu de pausa" as MenuP
 state "Preferencias\nmodo interno" as Pref
 state "Controles\nmodo interno" as Cont
 MenuP --> Pref : F
 Pref --> MenuP : F / Esc
 MenuP --> Cont : C
 Cont --> MenuP : voltar
}
state "Nome [10]" as Nome
state "Ranking [4]" as Ranking
[*] --> Principal
Destino --> Jogadores : Enter / clique\nselecionar destino
Jogadores --> Solo : um jogador
Jogadores --> Dupla : dois jogadores
Jogadores --> Principal : Sair / Esc
Solo --> F1S : escolher fase 1 / criar e salvar
Solo --> F2S : escolher fase 2 / criar e salvar
Dupla --> F1D : escolher fase 1 / criar e salvar
Dupla --> F2D : escolher fase 2 / criar e salvar
Solo --> Jogadores : Sair / Esc
Dupla --> Jogadores : Sair / Esc
Continuar --> Partida : save nao finalizado\ncriar fase e restaurar
Continuar --> Nome : resultado finalizado\nnomes pendentes
Continuar --> Continuar : finalizada + nomes confirmados\nrecusar retomada / orientar Novo Jogo
Partida --> Pausa : Esc / perder foco\ntentar salvar e interromper som
Pausa --> Partida : Esc / Continuar\nrelogio.restart()
Pausa --> Principal : opcao Menu
Partida --> Nome : vitoria / derrota\npublicar resultado e tentar salvar
Nome --> F2D : vitoria + fase 1 + dupla\nconfirmar nomes / manter tempo total
Nome --> Ranking : outras vitorias\nconfirmar nomes
Nome --> Principal : derrota apos confirmacao / Esc
Nome --> Partida : F2 [checkpoint disponivel]\nrestaurar / marcar assistida / salvar
Principal --> Ranking : opcao Ranking
Ranking --> Principal : Enter / Esc
Principal --> [*] : Sair / Esc\n[salvar_partida teve sucesso]
note right of Partida
Nao e um ID adicional: representa a fase ativa.
Qualquer tela pode receber evento Closed.
Fechamento so conclui apos salvamento bem-sucedido.
end note''')

diagram('19-sequencia-loop','Execucao | Loop principal e despacho de eventos','sequencia',
 'Ordem real do loop: entrada, limpeza, estado ativo, avisos e apresentação. Eventos são despachados diretamente à tela atual.',
 ['src/main.cpp','src/jogo.cpp','src/gerenciador_eventos.cpp','src/gerenciador_estados.cpp','src/fase.cpp'],
 r'''participant Jogo
participant "Gerenciador_Eventos" as Eventos
participant "Gerenciador_Grafico" as Grafico
participant "sf::RenderWindow" as Janela
participant "Gerenciador_Estados" as Estados
participant "Estado ativo\nMenu / Fase / Pause / Ranking / Nome" as Tela
loop enquanto janela aberta
 Jogo -> Eventos : executar()
 loop eventos pendentes
  Eventos -> Janela : pollEvent(evento)
  Eventos -> Eventos : processar_evento(evento)
  alt evento Closed
   Eventos -> Estados : salvar_partida()
   alt sucesso
    Eventos -> Grafico : fecharJanela()
   else falha
    note over Estados,Janela : manter janela aberta e informar erro
   end
  else evento Resized
   Eventos -> Grafico : resetarCamera()
  else outro evento
   Eventos -> Estados : get_estado(estadoAtual)
   Estados --> Eventos : Estado*
   Eventos -> Tela : tratar_evento(evento)
   opt evento troca de tela
    Tela -> Estados : set_estado_atual(destino)
    Estados -> Tela : destino->ao_entrar()
    note over Eventos : interrompe lote para nao reutilizar Enter
   end
  end
 end
 opt janela permanece aberta
  Jogo -> Grafico : limpar()
  Jogo -> Estados : executar()
  Estados -> Tela : executar()
  opt estado e uma Fase
   Tela -> Tela : executar_comum()\nacumular tempo / simular passos / desenhar
  end
  opt mensagem pendente
   Jogo -> Janela : desenhar aviso na vista da interface
  end
  Jogo -> Grafico : mostrar()
 end
end
note over Eventos,Tela
notificar(tecla) e a hierarquia Observers existem,
mas o loop atual utiliza Estado::tratar_evento.
end note''')

diagram('20-atividade-simulacao','Logica | Um passo de simulacao','atividade',
 'Ordem de atualização, percepção, colisões, eventos e condições de término; câmera e desenho ficam fora deste passo.',
 ['src/simulacao.cpp','src/fase.cpp','src/gerenciador_colisoes.cpp','Logica/sessao.h'],
 r'''start
if (Resultado ja finalizado?) then (sim)
 :Retornar FimPasso::Nenhum;
 stop
endif
:Copiar motor_fase para motor global;
:Receber comandos dos jogadores\natualizar protecao / montar alvos e estado anterior;
:Inimigos percebem terreno e alvos\narqueiro filtra linha de visao;
:Guardar estado anterior dos inimigos\ne coracoes para detectar eventos;
:jogadores.executar();
:inimigos.executar()\nIA / movimento / projeteis;
:Preservar motor_fase atualizado;
:Limitar personagens no eixo horizontal\ne eliminar flechas fora da area do mundo;
:gC.gerenciar_colisoes()\nobstaculos / inimigos / projeteis;
:Avancar animacao dos inimigos;
:Matar jogadores sem vida\nou em queda alem do limite;
:Comparar antes e depois\npublicar salto, dano, disparo, impacto,\ncoleta e inimigo derrotado;
:Incrementar sessao.passos\natualizar tempo dos jogadores;
if (Nenhum jogador vivo?) then (sim)
 :Retornar FimPasso::Derrota;
else (nao)
 if (Nenhum inimigo vivo?) then (sim)
  :Retornar FimPasso::Vitoria;
 else (nao)
  :Retornar FimPasso::Nenhum;
 endif
endif
:Fase::simular_passo recebe o retorno;
if (Houve resultado?) then (sim)
 :concluir(vitoria)\nfinalizar / publicar / tentar salvar / tela Nome;
else (nao)
 :verificar_checkpoint();
endif
stop
note right
Sessao usa passo fixo de 1/60 s.
Derrota tem prioridade quando ambos os grupos morrem.
O descarte fora da camera afeta apenas o desenho.
end note''')

diagram('21-sequencia-save-retomada','Persistencia | Salvar e retomar a partida','sequencia',
 'Captura completa, preservação de backup e escrita por substituição através do DAO selecionado; retomada valida entidades temporárias antes da troca.',
 ['src/fase.cpp','src/checkpoint.cpp','src/slots.cpp','src/dao_texto.cpp','src/arquivo.cpp','src/mundo_salvo.cpp','src/estado_entidade.cpp','src/menu_principal.cpp'],
 r'''participant "Fase / Menu_Principal" as Cliente
participant "Persistencia::Slots" as Slots
participant "DaoPartida\nDaoJson ou DaoTexto\nconforme Formato" as DAO
participant "SnapshotMundo\nfuncoes livres" as Snapshot
participant "Serializador" as Serial
participant "ArquivoJson\nfuncoes livres" as Arquivo
database "Arquivos locais\nJSON / TXT / .bak / .tmp" as Disco
group Salvar
 Cliente -> Cliente : Fase::salvar() / capturar()
 Cliente -> Snapshot : capturar_mundo(mundo)
 loop jogadores / inimigos / obstaculos
  Snapshot -> Serial : salvar(entidade)
  Serial --> Snapshot : Json com tipo e estado
 end
 Snapshot --> Cliente : snapshot + RNG + sessao + resultado + pontos
 Cliente -> Cliente : anexar checkpoint se existente
 Cliente -> Slots : salvar(dados)
 Slots -> Slots : validar(dados)\nvalidador registrado por Jogo
 opt destino ja existe
  Slots -> DAO : dao().ler(destino)
  DAO -> Arquivo : ler_json(destino)\nsomente DaoJson
  Arquivo -> Disco : ler destino
  Arquivo --> DAO : Json
  DAO --> Slots : dados anteriores
  Slots -> Slots : validar(anterior)
  Slots -> DAO : dao().salvar(destino.bak, anterior)
  DAO -> Arquivo : escrever_json(.bak, anterior)\nsomente DaoJson
 end
 Slots -> DAO : dao().salvar(destino, dados)
 DAO -> Arquivo : escrever_json(destino, dados)\nsomente DaoJson
 Arquivo -> Disco : escrever e fechar destino.tmp
 Arquivo -> Disco : substituir destino por rename / MoveFileExW
 note over Slots,Disco
  dao() devolve DaoJson (Formato::Json) ou DaoTexto (Formato::Texto).
  DaoTexto le e grava chave=valor com o mesmo .tmp + rename,
  sem passar por ArquivoJson.
  Save existente invalido bloqueia substituicao silenciosa.
  Falha remove .tmp e conserva o arquivo anterior.
 end note
end
group Continuar
 Cliente -> Slots : selecionar(numero) / ler()
 Slots -> DAO : dao().ler(caminho_atual())
 DAO -> Arquivo : ler_json(caminho)\nsomente DaoJson
 Arquivo -> Disco : ler JSON limitado a 8 MB / profundidade 32
 Arquivo --> DAO : Json
 DAO --> Slots : dados
 Slots -> Slots : validar(dados)
 Slots --> Cliente : dados validados
 note over Slots,DAO
  Se o arquivo do formato atual nao existe e o alternativo sim,
  ler() usa o outro DAO (DaoTexto ou DaoJson) e valida o resultado.
 end note
 Cliente -> Cliente : criar Fase1 ou Fase2 com carregar=true
 Cliente -> Cliente : Fase::restaurar(dados)\nvalidar checkpoint se houver
 Cliente -> Snapshot : restaurar_mundo(mundo, dados)
 Snapshot -> Snapshot : migrar v1 para v2 / validar sessao e resultado
 loop listas temporarias
  Snapshot -> Serial : carregar(Json)
  Serial --> Snapshot : unique_ptr<Entidade>
  Snapshot -> Snapshot : verificar grupo e identidade / incluir na lista
 end
 alt tudo valido
  Snapshot -> Snapshot : trocar listas / restaurar tempo, pontos e RNG\ninvalidar grade
  Snapshot --> Cliente : mundo restaurado
  Cliente -> Cliente : encaixar plataformas / recomputar limites
  alt resultado finalizado e nomes confirmados
   Cliente -> Cliente : recusar retomada / orientar Novo Jogo
  else retomada disponivel
   Cliente -> Cliente : registrar fase no Gerenciador_Estados\nselecionar Fase ou Nome (resultado pendente)
  end
 else validacao falha
  Snapshot -> Snapshot : descartar temporarios / preservar mundo e RNG
  Snapshot --> Cliente : excecao com mensagem
 end
end''')

diagram('22-sequencia-resultado','Resultado | Nomes, rankings e proxima fase','sequencia',
 'Confirmação após vitória ou derrota, regras das tentativas assistidas, deduplicação por ID e avanço para Fase2Dupla.',
 ['src/fase.cpp','src/nome.cpp','Estados/identificador.h','src/pontos.cpp','src/repositorio_ranking.cpp'],
 r'''actor Participante
participant "Fase" as Fase
participant "Nome" as Nome
participant "Gerenciador_Estados" as Estados
participant "RepositorioRanking\nranking.json" as Tempo
participant "RepositorioPontos\nranking-pontos.json" as Pontos
participant "Slots" as Save
Fase -> Fase : concluir(venceu)
Fase -> Fase : resultado.finalizada=true\npublicar Vitoria(+500) ou Derrota
Fase -> Save : salvar snapshot do resultado
Fase -> Estados : set_estado_atual(Nome)
Estados -> Nome : ao_entrar()
loop um nome por participante
 Participante -> Nome : digitar nome / Enter
 Nome -> Nome : validar nome e acumular
end
Nome -> Fase : registrar_resultado(nomes)
alt nomes ja confirmados
 Fase -> Save : salvar novamente
else primeira confirmacao
 opt vitoria e tentativa nao assistida
  Fase -> Tempo : registrar(Resultado)
  Tempo -> Tempo : validar / ignorar ID repetido / gravar
 end
 opt pontos > 0 e tentativa nao assistida
  Fase -> Pontos : registrar(ResultadoPontos)
  Pontos -> Pontos : validar / ignorar ID repetido / gravar
 end
 Fase -> Fase : preencher nome dos jogadores\nmarcar nomes_confirmados\nranking_registrado = vitoria && !assistida
 Fase -> Save : salvar()
end
Fase --> Nome : confirmacao concluida
alt vitoria + fase 1 + dupla
 Nome -> Nome : criar Fase2(9, false)\npropagar assistida e passos anteriores
 Nome -> Save : proxima->salvar()
 Nome -> Estados : adicionar_estado(proxima)\nset_estado_atual(Fase2Dupla)
else outra vitoria
 Nome -> Estados : set_estado_atual(Ranking)
else derrota
 Nome -> Estados : set_estado_atual(Principal)
end
note over Nome,Save
Falhas de gravacao lancam excecao; o gerenciador mostra a mensagem.
ID evita duplicar registro quando a confirmacao e repetida.
Esc antes de confirmar preserva o resultado pendente em Continuar.
end note''')

diagram('23-ia-arqueiro','IA | Estados do arqueiro','estados',
 'Seleção do alvo vivo mais próximo, antecipação de disparo, perda do alvo e recarga, conforme decidir_arqueiro.',
 ['Logica/comportamento.h','src/arqueiro.cpp','Recursos/configuracao.h','src/simulacao.cpp'],
 r'''
state "Patrulha" as Patrulha
state "Preparando\norientar para o alvo" as Preparando
state "Recarga\nrecarregar controla a duracao" as Recarga
[*] --> Patrulha
Patrulha --> Preparando : alvo valido / preparar=1
Preparando : [mesmo alvo] / incrementar preparacao
Preparando : [alvo mudou] / reiniciar preparacao
Preparando --> Recarga : preparacao >= 30\nretornar true / atirar()
Preparando --> Patrulha : nenhum alvo / preparacao=0
Patrulha --> Recarga : [recarregando]
Preparando --> Recarga : [recarregando]\npreparacao=0
Recarga --> Recarga : [recarregando]\npreparacao=0
Recarga --> Preparando : recarga terminou + alvo valido
Recarga --> Patrulha : recarga terminou + sem alvo
note bottom of Preparando
Alvo vivo, distancia euclidiana <= 650,
diferenca vertical <= 120.
Simulacao bloqueia alvo atras de solido.
Configuracao: preparacao 30; recarga 100.
end note''')

diagram('24-ia-corpo-a-corpo','IA | Zumbi e gigante','estados',
 'Perseguição limitada do zumbi e ciclo de preparação, golpe e recuperação do gigante. Os estados pertencem a EstadoCorpo.',
 ['Logica/corpo_a_corpo.h','src/zumbi.cpp','src/gigante.cpp'],
 r'''
state "Zumbi" as Zumbi {
 state "Patrulha" as ZPat
 state "Perseguindo" as ZPer
 [*] --> ZPat
 ZPat --> ZPer : alvo vivo\n|dx| <= 220 / |dy| <= 90\n|alvo.x - origem| <= 300
 ZPer --> ZPat : alvo fora do alcance ou da regiao
 ZPat --> ZPat : |x - origem| > 100\ninverter para a origem
}
state "Gigante" as Gigante {
 state "Patrulha" as GPat
 state "Preparando" as GPrep
 state "Golpe" as GGolpe
 state "Recuperando" as GRec
 [*] --> GPat
 GPat --> GPrep : alvo vivo / |dx| <= 100 / |dy| <= 90\ntravar direcao / passos=0
 GPrep --> GGolpe : 42 passos\npassos=0
 GGolpe --> GRec : 12 passos\nalvo=-1 / passos=0
 GPrep --> GRec : alvo morreu\nalvo=-1 / passos=0
 GGolpe --> GRec : alvo morreu\nalvo=-1 / passos=0
 GRec --> GPat : 60 passos\npassos=0
 GPat --> GPat : |x - origem| > 100\ninverter para a origem
}
note bottom of Gigante
Gigante nao usa o estado Perseguindo.
Dano de contato somente durante Golpe.
Estado e contadores sao persistidos.
end note''')

diagram('25-checkpoint','Checkpoint | Gravacao segura e recuperacao','atividade',
 'Condições verificadas a cada 60 passos, captura por região e recuperação após derrota com marcação assistida.',
 ['src/checkpoint.cpp','src/nome.cpp','src/fase.cpp'],
 r'''start
partition "Gravar checkpoint durante a partida" {
 if (Multiplo de 60 passos e nao finalizada?) then (sim)
  if (Todos vivos, com vida, apoiados\ne na mesma regiao de 4000 unidades?) then (sim)
   if (Sem inimigo ou flecha a menos de 750\ne sem espinho proximo?) then (sim)
    if (Regiao maior que regiao_checkpoint?) then (sim)
     :capturar_mundo / substituir checkpoint em memoria;
     if (salvar() teve sucesso?) then (sim)
      :Mostrar aviso de checkpoint salvo;
     else (nao)
      :Restaurar checkpoint e regiao anteriores\nmostrar falha;
     endif
    endif
   endif
  endif
 endif
}
:Partida continua ate derrota\neste caminho representa a opcao de recuperar;
partition "Recuperar pela tela Nome" {
 if (F2 e finalizada e derrota\ne nomes nao confirmados e checkpoint existe?) then (sim)
  :Capturar mundo atual para rollback;
  :Copiar checkpoint\npreservar passos atuais e anteriores\nacumulador=0 / assistida=true;
  :restaurar(novo) / set_tempo_jogadores();
  if (Restauracao e salvar tiveram sucesso?) then (sim)
   :Retornar para a fase ativa;
   :Tentativa assistida\nnao registrar nos rankings;
  else (nao)
   :Restaurar mundo anterior\npropagar excecao / permanecer em Nome;
  endif
 else (nao)
  :Recuperacao indisponivel;
 endif
}
stop''')

(OUT/'diagramas.json').write_text(json.dumps(MANIFEST,ensure_ascii=False,indent=2))
print('Total de diagramas:',len(MANIFEST))
