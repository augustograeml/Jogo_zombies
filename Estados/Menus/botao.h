#pragma once
#include <vector>
#include <utility>
#include <SFML/Graphics.hpp>

using namespace std;

namespace Estados
{
    namespace Menu
    {
        class Botao
        {
            private:
                sf::Font fonte;

                string opcao;
                sf::Vector2f coordenada;
                sf::Text texto;
            public:
                Botao();
                ~Botao() = default;

                void set_texto(string t);
                void set_coordenadas(sf::Vector2f coord);
                sf::Text get_texto();
        };
    }
}
