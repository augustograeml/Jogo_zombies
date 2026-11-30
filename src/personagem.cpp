#include "../Entidades/Personagens/personagem.h"

namespace Entidades
{
    namespace Personagens
    {
        Personagem::Personagem(sf::Vector2f pos, sf::Vector2f vel, int f) : Entidade(), forca(f)
        {
            corpo.setPosition(pos);
            velocidade = vel;
        }

        Personagem::~Personagem() = default;

        void Personagem::set_forca(int forc)
        {
            forca = forc;
        }

        int Personagem::get_forca() const
        {
            return forca;
        }

        void Personagem::colidir(Entidade*, int)
        {
        }

        void Personagem::atacar(Entidade*)
        {
        }
    }
}
