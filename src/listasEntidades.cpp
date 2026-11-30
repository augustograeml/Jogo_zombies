#include "../Listas/listaEntidades.h"
 
 namespace Listas
 {
    ListaEntidade::ListaEntidade() = default;
    void ListaEntidade::incluir(Entidades::Entidade* pE)
    {
        LEs.incluir(pE);
    }
    void ListaEntidade::remover(Entidades::Entidade* pE)
    {
        LEs.remover(pE);
    }

    int ListaEntidade::get_tamanho() const
    {
        return LEs.get_tamanho();
    }
    void ListaEntidade::desenhar()
    {
        Lista<Entidades::Entidade>::Iterador aux = LEs.get_primeiro();
        while (aux != nullptr)
        {
            if((*aux)->get_vivo())
            (*aux)->desenhar();
            aux++;
        }
    }
    
    void ListaEntidade::desenhar(const sf::FloatRect& area)
    {
        for (auto it = LEs.get_primeiro(); it != nullptr; ++it)
            if ((*it)->get_vivo() && area.intersects((*it)->get_corpo()->getGlobalBounds())) (*it)->desenhar();
    }
    void ListaEntidade::executar()
    {
        Lista<Entidades::Entidade>::Iterador aux = LEs.get_primeiro();
        while (aux != nullptr)
        {
            (*aux)->executar();
            aux++;
        }        
    }

    Lista<Entidades::Entidade>::Iterador ListaEntidade::get_primeiro()
    {
        return LEs.get_primeiro();
    }

}
