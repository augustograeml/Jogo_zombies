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
                //o deselecionar é necessario porque como o loop pra rodar o jogo eh rapido pode acontecer de uma opcao ser selecionada duplicada no menu
                bool selecionado, deselecionado, inicio;

                sf::Font* fonte;
                sf::Texture* imagem;
                
                vector<string> opcoes;
                vector<sf::Vector2f> coordenadas;
                vector<sf::Text> textos;
                vector<sf::Text> copia;
                //tamanhos para fonte pq cada palavra tem um tamanho de fonte diferente
                vector<size_t> tamanhos; 
            public:
                bool capturando_controle() const {return controles_abertos && controles.capturando();}
                Pause(int id);
                ~Pause();

                void inicializa_valores();
                void loop_evento();
                void mostrar_menu();
                void executar();
                void tratar_evento(const sf::Event& evento) override;
        };
    }
}
