#pragma once
namespace Persistencia { class Serializador; }
#include "obstaculo.h"
#include "../Personagens/jogador.h"

namespace Entidades
{
    namespace Obstaculos
    {
        class Coracao : public Obstaculo
        {
        friend class Persistencia::Serializador;
            private:
                int cura;
            public:
                Coracao(Vector2f pos = Vector2f(0.f, 0.f));
                bool e_coletavel() const override { return true; }

                int get_cura() const {return cura;}

                
                void curar(Entidades::Personagens::Jogador* pJ);
                void colidir(Entidade* pE, int a);
               
        };
    }
}
