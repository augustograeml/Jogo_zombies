#include "../Recursos/escala.h"
#include "../Recursos/catalogo.h"
#include "../Persistencia/aleatorio.h"
#include "../Entidades/Obstaculos/coracao.h"

namespace Entidades
{
    namespace Obstaculos
    {
        Coracao::Coracao(sf::Vector2f pos): Obstaculo(pos), cura(20)
        {
            this->setSkin("Design/imagens/saude.png");
            Recursos::dimensionar_objeto(corpo,*Textura,Recursos::Escala::coracao);
            int dificil = Persistencia::sortear(10);
            if(dificil == 7)
                cura = 5;
        }

        void Coracao::curar(Entidades::Personagens::Jogador* pJ)
        {
            pJ->curar(cura);
        }
        void Coracao::colidir(Entidade* pE, int)
        {
            Entidades::Personagens::Jogador* aux = static_cast<Entidades::Personagens::Jogador*> (pE);
            curar(aux);
            morrer();
        }
    }
}
