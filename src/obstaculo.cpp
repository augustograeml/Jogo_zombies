#include "../Entidades/Obstaculos/obstaculo.h"
#include "../Fisica/apoio_plataforma.h"

namespace Entidades
{
    namespace Obstaculos
    {
        Obstaculo::Obstaculo(sf::Vector2f pos) : Entidade(pos) {}

        void Obstaculo::atualizar() {
            if (!e_superficie()) return;

            // Apoio fixo idealizado: nao simula vigas nem a carga dos personagens.
            // A ancoragem parte do repouso, inclusive se um save trouxe velocidade.
            const auto forcas = Fisica::forcas_da_plataforma_fixa();
            velocidade = {0.f, forcas.aceleracao()}; // dt = 1 passo de simulacao
            if (velocidade.y != 0.f) corpo.move(velocidade);
        }
    }
}
