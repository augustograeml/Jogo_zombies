#include "../Recursos/escala.h"
#include "../Recursos/catalogo.h"
#include "../Persistencia/aleatorio.h"
#include "../Entidades/Obstaculos/caixa.h"

namespace Entidades
{
    namespace Obstaculos
    {
        Caixa::Caixa(sf::Vector2f pos) : Obstaculo(pos), atrapalha(false)
        {
            int i = Persistencia::sortear(10);
            if(i == 2)
                atrapalha = true;

            //se o jogador pular em cima da caixa e ela for fragil ela quebra

            this->setSkin("Design/imagens/caixa.png");
            Recursos::dimensionar_objeto(corpo,*Textura,Recursos::Escala::caixa);
            this->set_vida(20);
        }

    }
}
