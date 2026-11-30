#pragma once
#include "menu.h"
using namespace std;

namespace Estados
{
    namespace Menus
    {
        class Menu_Jogadores : public Menu
        {
            private:
                bool jogador2;
            public:
                Menu_Jogadores(int id);
                ~Menu_Jogadores() override = default;

                bool get_jogador2();

                void inicializa_valores();
                void selecionar();
        };
    }
}
