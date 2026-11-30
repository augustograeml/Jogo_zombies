//codigo reaproveitado do Peteco

#include "../Observers/observer_tecla.h"

namespace Observers
{
    Observer_Tecla::Observer_Tecla(int n) : Observer(), numero(n)
    {

    }

    Observer_Tecla::~Observer_Tecla()
    {

    }

    void Observer_Tecla::atualizar(Keyboard::Key)
    {

    }

    void Observer_Tecla::tecla_pressionada(Keyboard::Key)
    {

    }

    void Observer_Tecla::tecla_solta(Keyboard::Key)
    {

    }
}