#include "../Recursos/escala.h"
#include "../Entidades/projetil.h"
namespace Entidades {
Projetil::Projetil(sf::Vector2f pos, bool dir) : Entidade(pos), dano(2), direcao(dir) {
    corpo.setSize(Recursos::Escala::projetil); corpo.setFillColor(sf::Color::Red);
    velocidade = {dir ? 12.f : -12.f, 0.f};
}
Projetil::~Projetil() = default;
void Projetil::executar() { if (vivo) mover(); }
void Projetil::atualizar() { corpo.move(velocidade); }
void Projetil::mover() {
    if (nochao) { morrer(); return; }
    corpo.move(sf::Vector2f(0.f, 0.1f) + velocidade);
}
void Projetil::danar(Entidade* alvo) { if (alvo) alvo->receber_dano(dano); }
void Projetil::colidir(Entidade* alvo, int lado) {
    if (vivo && lado) { danar(alvo); morrer(); }
}
}
