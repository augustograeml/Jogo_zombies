#include "../Estados/Fases/construtor_cenario.h"
#include "../Estados/Fases/fase.h"
#include "../Recursos/catalogo.h"
#include "../Persistencia/aleatorio.h"
#include <algorithm>
#include <stdexcept>
#include <vector>
namespace Estados::Fases {
namespace {
// Marcador representa a celula imediatamente acima do apoio, nao o topo da cabeca.
Entidades::Entidade* assentar(Entidades::Entidade* e,sf::Vector2f celula) {
    const auto t=e->get_corpo()->getSize();
    e->Entidades::Entidade::setPosicao({celula.x+(TAM-t.x)/2,celula.y+TAM-t.y});
    return e;
}
}
void ConstrutorCenario::inimigos(const std::string& caminho, Listas::ListaEntidade& inimigos) {
    int y = 0;
    for (const auto& linha : Recursos::validar_mapa(caminho)) {
        int x = 0;
        for (char tipo : linha) {
            const sf::Vector2f pos(x++ * TAM, y * TAM);
            if (tipo == '3') inimigos.incluir(assentar(new Entidades::Personagens::Zumbi(pos, {0, 0}),pos));
            if (tipo == '4') inimigos.incluir(assentar(new Entidades::Personagens::Arqueiro(pos, {0, 0}),pos));
            if (tipo == '9') inimigos.incluir(assentar(new Entidades::Personagens::Gigante(pos, {0, 0}),pos));
        }
        ++y;
    }
}
void ConstrutorCenario::obstaculos(const std::string& caminho, Listas::ListaEntidade& obstaculos) {
    int y = 0;
    for (const auto& linha : Recursos::validar_mapa(caminho)) {
        int x = 0;
        for (char tipo : linha) {
            const sf::Vector2f pos(x++ * TAM, y * TAM);
            using namespace Entidades::Obstaculos;
            switch (tipo) {
                case '0': obstaculos.incluir(new Neve(pos)); break;
                case '5': obstaculos.incluir(assentar(new Espinho(pos),pos)); break;
                case '6': obstaculos.incluir(assentar(new Coracao(pos),pos)); break;
                case '7': obstaculos.incluir(new Musgo(pos)); break;
                case '8': obstaculos.incluir(assentar(new Caixa(pos),pos)); break;
                default: break;
            }
        }
        ++y;
    }
}

namespace {
struct Marcador { char tipo; sf::Vector2f pos; };

std::vector<Marcador> marcadores(const std::string& caminho) {
    std::vector<Marcador> resultado;
    int y = 0;
    for (const auto& linha : Recursos::validar_mapa(caminho)) {
        int x = 0;
        for (char tipo : linha) {
            resultado.push_back({tipo, {x++ * TAM, y * TAM}});
        }
        ++y;
    }
    return resultado;
}

int quantidade(int minimo, int maximo) {
    return minimo + Persistencia::sortear(maximo - minimo + 1);
}
}

void ConstrutorCenario::inimigos(const std::string& caminho, Listas::ListaEntidade& destino, int fase) {
    if (fase < 1 || fase > 2) throw std::runtime_error("Fase invalida para geracao de inimigos.");
    std::vector<Marcador> por_tipo[3];
    for (const auto& marcador : marcadores(caminho)) {
        if (marcador.tipo == '3') por_tipo[0].push_back(marcador);
        if (marcador.tipo == '4') por_tipo[1].push_back(marcador);
        if (marcador.tipo == '9') por_tipo[2].push_back(marcador);
    }
    const int minimos[3] = {25, 8, 2};
    const int maximos[3] = {30, 10, 3};
    for (int tipo = 0; tipo < 3; ++tipo) {
        auto& candidatos = por_tipo[tipo];
        std::shuffle(candidatos.begin(), candidatos.end(), Persistencia::motor());
        const int minimo = std::min(minimos[tipo], static_cast<int>(candidatos.size()));
        const int maximo = std::min(maximos[tipo], static_cast<int>(candidatos.size()));
        for (int i = 0; i < quantidade(minimo, maximo); ++i) {
            const auto pos = candidatos[i].pos;
            Entidades::Entidade* inimigo = tipo == 0
                ? static_cast<Entidades::Entidade*>(new Entidades::Personagens::Zumbi(pos, {0, 0}))
                : tipo == 1
                    ? static_cast<Entidades::Entidade*>(new Entidades::Personagens::Arqueiro(pos, {0, 0}))
                    : static_cast<Entidades::Entidade*>(new Entidades::Personagens::Gigante(pos, {0, 0}));
            destino.incluir(assentar(inimigo, pos));
        }
    }
}

void ConstrutorCenario::obstaculos(const std::string& caminho, Listas::ListaEntidade& destino, int fase) {
    if (fase < 1 || fase > 2) throw std::runtime_error("Fase invalida para geracao de obstaculos.");
    // O piso permanece inteiro para conservar as plataformas. Os elementos
    // opcionais usam os próprios marcadores seguros do mapa, em subconjuntos
    // aleatórios, sem criar perigos novos no percurso.
    using namespace Entidades::Obstaculos;
    std::vector<Marcador> opcionais[3];
    for (const auto& marcador : marcadores(caminho)) {
        if (marcador.tipo == '0') destino.incluir(new Neve(marcador.pos));
        if (marcador.tipo == '7') destino.incluir(new Musgo(marcador.pos));
        if (marcador.tipo == '5') opcionais[0].push_back(marcador);
        if (marcador.tipo == '6') opcionais[1].push_back(marcador);
        if (marcador.tipo == '8') opcionais[2].push_back(marcador);
    }
    const int minimos[3] = {8, 15, 10};
    const int maximos[3] = {18, 30, 20};
    for (int tipo = 0; tipo < 3; ++tipo) {
        auto& candidatos = opcionais[tipo];
        std::shuffle(candidatos.begin(), candidatos.end(), Persistencia::motor());
        const int minimo = std::min(minimos[tipo], static_cast<int>(candidatos.size()));
        const int maximo = std::min(maximos[tipo], static_cast<int>(candidatos.size()));
        for (int i = 0; i < quantidade(minimo, maximo); ++i) {
            const auto pos = candidatos[i].pos;
            Entidades::Entidade* obstaculo = tipo == 0
                ? static_cast<Entidades::Entidade*>(assentar(new Espinho(pos), pos))
                : tipo == 1
                    ? static_cast<Entidades::Entidade*>(assentar(new Coracao(pos), pos))
                    : static_cast<Entidades::Entidade*>(assentar(new Caixa(pos), pos));
            destino.incluir(obstaculo);
        }
    }
}
}
