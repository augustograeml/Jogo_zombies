#pragma once
namespace Persistencia { class Serializador; }
#include "obstaculo.h"
#include "../Personagens/jogador.h"

namespace Entidades
{
    namespace Obstaculos
    {
        class Neve : public Obstaculo
        {
        friend class Persistencia::Serializador;
            private:
                bool escorrega;
            public:
                Neve(Vector2f pos = Vector2f(0.f, 0.f));
                bool e_solido() const override { return true; }
                bool e_superficie() const override { return true; }
                bool e_escorregadio() const override { return true; }

                bool get_escorrega() const {return escorrega;}
                void escorregar(Entidades::Personagens::Jogador* pJ);

                void colidir(Entidade* pE, int a);
        };
    }
}
