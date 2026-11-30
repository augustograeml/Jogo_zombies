#include "../Entidades/Obstaculos/neve.h"
#include "../Recursos/plataforma.h"

namespace Entidades
{
    namespace Obstaculos
    {
        Neve::Neve(Vector2f pos): Obstaculo(pos), escorrega(true)
        {
            this->setSkin("Design/imagens/plataforma.png");
            corpo.setTextureRect(Recursos::trecho_plataforma(pos));
            this->set_vida(1);
        }

        void Neve::escorregar(Entidades::Personagens::Jogador* pJ)
        {
            if(get_escorrega())
            {
                pJ->pousar(true);
            }
        }
        void Neve::colidir(Entidade* pE, int)
        {
            Entidades::Personagens::Jogador* aux = static_cast<Entidades::Personagens::Jogador*> (pE);
            escorregar(aux);
        }
    }
}
