#pragma once
namespace Persistencia { class Serializador; }
#include "../entidade.h"

namespace Entidades
{
    namespace Obstaculos
    {
        class Obstaculo : public Entidade
        {
        friend class Persistencia::Serializador;
            public:
                explicit Obstaculo(Vector2f pos = Vector2f(0.f, 0.f));
                ~Obstaculo() override = default;
                virtual bool e_solido() const { return false; }
                virtual bool e_superficie() const { return false; }
                virtual bool e_escorregadio() const { return false; }
                bool e_coletavel() const override { return false; }

                virtual void executar() {}
                virtual void mover() {}
                void atualizar() override;
                void colidir(Entidade*, int) override {}
        };
    }
}
