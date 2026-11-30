#pragma once
namespace Persistencia { class Serializador; }
#include "entidade.h"

namespace Entidades
{
    class Projetil : public Entidade
    {
        friend class Persistencia::Serializador;
        private:
            int dano;
            bool direcao;
        public:
         Projetil(sf::Vector2f pos, bool dir);
         ~Projetil();

        int get_dano() const {return dano;}
        void mover();
        void danar(Entidade* pE);
        void atualizar();
        void colidir(Entidade* pE, int a);

        void executar();
    };
}
