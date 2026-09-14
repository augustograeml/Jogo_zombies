#pragma once
#include <SFML/Graphics.hpp>
#include <cmath>
namespace Interface {
// Previsao curta com velocidade relativa; nenhuma alteracao na simulacao.
inline bool flecha_ameaca(sf::FloatRect flecha,sf::Vector2f velocidade,sf::FloatRect jogador,sf::Vector2f movimento) {
    float vx=velocidade.x-movimento.x;if(std::abs(vx)<.01f)return false;
    float tempo=(jogador.left+jogador.width*.5f-flecha.left)/vx;
    if(tempo<0 || tempo>90)return false;
    float y=flecha.top+(velocidade.y-movimento.y)*tempo;
    return y+flecha.height>=jogador.top && y<=jogador.top+jogador.height;
}
}
