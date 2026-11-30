#pragma once
namespace Persistencia { class Serializador; }
#include "obstaculo.h"
#include "../Personagens/jogador.h"

namespace Entidades
{
    namespace Obstaculos
    {
        class Musgo : public Obstaculo
        {
        friend class Persistencia::Serializador;
            private:
                bool gosmento;
            public:
                Musgo(sf::Vector2f pos);
                bool e_solido() const override { return true; }
                bool e_superficie() const override { return true; }

                bool get_gosmento() const {return gosmento;}
                void gosmar(Entidades::Personagens::Jogador* pJ);

                void colidir(Entidade* pE, int a);
        };
    }
}
