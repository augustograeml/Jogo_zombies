//codigo reaproveitado do Peteco

#pragma once

#include "lista.h"
#include "../Entidades/entidade.h"

 // Coleção
namespace Listas
{
    class ListaEntidade
    {
        private:
            Lista<Entidades::Entidade> LEs;
        public:
            ListaEntidade();
            ~ListaEntidade() = default;
            void limpar() { LEs.limpar(); }
            void trocar(ListaEntidade& outra) noexcept { LEs.trocar(outra.LEs); }
            void incluir(Entidades::Entidade* pE);
            void remover(Entidades::Entidade *pE);
            int get_tamanho() const;
            void desenhar();
            void desenhar(const sf::FloatRect& area_visivel);
            void executar();
            Lista<Entidades::Entidade>::Iterador get_primeiro();
        };
}
