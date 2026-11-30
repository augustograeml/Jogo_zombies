//codigo reaproveitado do Peteco

#include "../Entidades/entidade.h"
#include "../Recursos/catalogo.h"
#include <algorithm>
#include <stdexcept>

using namespace std;

namespace Entidades
{
    Entidade::Entidade(sf::Vector2f pos):
        Ente(sf::Vector2f(TAM, TAM)), pausado(false),
        velocidade(0.f, 0.f), vivo(true), vida(20), nochao(false)
    {
        corpo.setPosition(pos);
    }

    Entidade::~Entidade()
    {

    }

    void Entidade::executar()
    {
            this->mover();
            this->atualizar();
    }
    void Entidade::setPosicao(Vector2f p)
    {
        corpo.setPosition(p);
    }
    void Entidade::morrer()
    {
        set_vivo(0);
    }
    bool Entidade::receber_dano(int dano, unsigned duracao) {
        if (!vivo || dano <= 0 || protecao) return false;
        vida = std::max(0, vida - dano);
        reacao_visual=12;
        if (protege_apos_dano()) protecao = duracao;
        if (vida == 0) morrer();
        return true;
    }
    void Entidade::curar(int quantidade, int maxima) {
        if (vivo && quantidade > 0) vida = std::min(maxima, vida + quantidade);
    }
    void Entidade::setSkin(const std::string filename)
    {
        Textura = Recursos::textura(filename);
        corpo.setTexture(Textura.get());
    }

}
