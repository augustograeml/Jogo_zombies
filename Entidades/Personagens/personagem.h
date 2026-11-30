#pragma once
namespace Persistencia { class Serializador; }
#include "../entidade.h"

namespace Entidades
{
    namespace Personagens
    {
        class Personagem : public Entidade
        {
        friend class Persistencia::Serializador;
            protected:
                int forca;
            public:
                Personagem(sf::Vector2f pos, sf::Vector2f vel, int f = 5);
                ~Personagem() override;

                void set_forca(int forc);
                int get_forca() const;
                
                virtual void executar() = 0;
                // Nem todo personagem reage a colisoes ou executa um ataque.
                // O comportamento neutro evita obrigar subclasses a repetir
                // metodos vazios.
                void colidir(Entidade* pE, int a) override;
                virtual void atacar(Entidade* jg);
                
                virtual void mover() = 0;
                virtual void atualizar() = 0;
                
        };
    }
}
