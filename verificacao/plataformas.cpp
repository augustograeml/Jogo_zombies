#include "../Entidades/Obstaculos/caixa.h"
#include "../Entidades/Obstaculos/coracao.h"
#include "../Entidades/Obstaculos/musgo.h"
#include "../Entidades/Obstaculos/neve.h"
#include "../Fisica/apoio_plataforma.h"
#include "../Logica/mundo.h"
#include "../Persistencia/entidades.h"

#include <iostream>
#include <stdexcept>

namespace {
void verificar(bool condicao, const char* mensagem) {
    if (!condicao) throw std::runtime_error(mensagem);
}

void peso_e_reacao_se_equilibram() {
    const auto forcas = Fisica::forcas_da_plataforma_fixa();
    verificar(forcas.peso > 0.f, "peso deve apontar para baixo no eixo Y");
    verificar(forcas.peso == Recursos::Configuracao::gravidade, "peso por unidade de massa deve usar a gravidade do jogo");
    verificar(forcas.reacao < 0.f, "reacao deve apontar para cima no eixo Y");
    verificar(forcas.aceleracao() == 0.f, "peso e reacao devem se anular exatamente");
    const Fisica::ForcasVerticaisPlataforma so_peso{forcas.peso, 0.f};
    verificar(so_peso.aceleracao() == forcas.peso, "sem reacao o peso acelera para baixo");
}

void plataformas_permanecem_em_repouso() {
    Listas::ListaEntidade jogadores, inimigos, obstaculos;
    Gerenciadores::Gerenciador_Colisoes colisoes(obstaculos, jogadores, inimigos);
    Logica::Sessao sessao;
    Logica::ResultadoPartida resultado;
    Logica::Pontuacao pontuacao;
    Logica::Eventos eventos;
    std::mt19937 motor(1);
    std::string partida;
    Logica::Mundo mundo{jogadores, inimigos, obstaculos, colisoes, sessao,
                        resultado, pontuacao, eventos, motor, partida, 7, 1};

    using namespace Entidades::Obstaculos;
    using Persistencia::Serializador;
    const sf::Vector2f pos_neve{26.5f, 172.25f}, pos_musgo{113.75f, 194.5f};
    auto* neve = new Neve(pos_neve);
    obstaculos.incluir(neve);
    Musgo original(pos_musgo);
    // O formato legado aceita velocidade, mas ela nao deve mover uma plataforma fixa.
    original.setVelocidade({3.f, 2.f});
    auto restaurado = Serializador::carregar(Serializador::salvar(original));
    auto* musgo = restaurado.get();
    verificar(musgo->getPosicao() == pos_musgo && musgo->getVelocidade() == sf::Vector2f(3.f, 2.f),
              "a restauracao deve manter a posicao e ler a velocidade legada");
    obstaculos.incluir(restaurado.release());

    const sf::Vector2f pos_caixa{318.f, 205.f}, pos_coracao{520.f, 250.f};
    auto* caixa = new Caixa(pos_caixa);
    auto* coracao = new Coracao(pos_coracao);
    obstaculos.incluir(caixa);
    obstaculos.incluir(coracao);
    const sf::Vector2f velocidade_nao_plataforma{1.f, 2.f};
    caixa->setVelocidade(velocidade_nao_plataforma);
    coracao->setVelocidade(velocidade_nao_plataforma);

    for (int i = 0; i < 240; ++i) {
        Logica::simular(mundo);
        verificar(neve->getPosicao() == pos_neve && neve->getVelocidade() == sf::Vector2f{},
                  "neve deve manter posicao e repouso exatos");
        verificar(musgo->getPosicao() == pos_musgo && musgo->getVelocidade() == sf::Vector2f{},
                  "apoio deve manter o musgo restaurado em repouso na posicao salva");
        verificar(caixa->getPosicao() == pos_caixa && caixa->getVelocidade() == velocidade_nao_plataforma,
                  "caixa nao deve receber a restricao de plataforma");
        verificar(coracao->getPosicao() == pos_coracao && coracao->getVelocidade() == velocidade_nao_plataforma,
                  "coracao nao deve receber a restricao de plataforma");
    }
    verificar(sessao.passos == 240, "a simulacao deve executar todos os passos");
}
}

int main() {
    try {
        peso_e_reacao_se_equilibram();
        plataformas_permanecem_em_repouso();
        std::cout << "Equilibrio das plataformas: OK\n";
    } catch (const std::exception& erro) {
        std::cerr << erro.what() << '\n';
        return 1;
    }
}
