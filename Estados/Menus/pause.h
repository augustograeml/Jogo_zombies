#pragma once 
#include "../estado.h"
#include "../../Interface/controles.h"
#include "../../Gerenciadores/gerenciador_grafico.h"
#include "../Fases/fase.h"
#include <SFML/Graphics.hpp>

namespace Estados
{
    namespace Menus
    {
        class Pause : public Estado
        {
            protected:
                 static Gerenciadores::Gerenciador_Grafico* pGG;
                int pos;
                bool preferencias_abertas=false;
                int preferencia=0;
                bool controles_abertos=false;
                Interface::MenuControles controles;
                sf::Texture imagem;
            public:
                Pause(int id);
                ~Pause();

                void inicializa_valores();
                void mostrar_menu();
                void executar();
                void tratar_evento(const sf::Event& evento) override;
        };
    }
}
