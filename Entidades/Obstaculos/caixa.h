#pragma once
namespace Persistencia { class Serializador; }
#include "obstaculo.h"

namespace Entidades
{
    namespace Obstaculos
    {
        class Caixa : public Obstaculo
        {
        friend class Persistencia::Serializador;
            private:
                bool atrapalha;
            public:
                Caixa(Vector2f pos = Vector2f(0.f, 0.f));
                bool e_solido() const override { return true; }
        };
    }
}
