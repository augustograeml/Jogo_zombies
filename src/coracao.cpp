#include "../Recursos/escala.h"
#include "../Interface/preferencias.h"
#include "../Recursos/catalogo.h"
#include "../Persistencia/aleatorio.h"
#include "../Entidades/Obstaculos/coracao.h"

namespace Entidades
{
    namespace Obstaculos
    {
        Coracao::Coracao(sf::Vector2f pos,int quantidade): Obstaculo(pos,false, true, false,false,false), cura(quantidade)
        {
            this->setSkin("Design/imagens/saude.png");
            Recursos::dimensionar_objeto(corpo,*Textura,Recursos::Escala::coracao);
        }

        Coracao::~Coracao()
        {

        }

        void Coracao::executar()
        {
            
        }

        void Coracao::mover()
        {
            
        }

        void Coracao::atualizar()
        {
            
        }


        void Coracao::curar(Entidades::Personagens::Jogador* pJ)
        {
            pJ->curar(cura);
        }
        void Coracao::colidir(Entidade* pE, int a)
        {
            Entidades::Personagens::Jogador* aux = static_cast<Entidades::Personagens::Jogador*> (pE);
            const int antes=aux->get_vida();
            curar(aux);
            if(aux->get_vida()>antes) morrer();
        }
    }
}

namespace Entidades::Obstaculos {
void Coracao::desenhar() {
    Ente::desenhar();
    sf::Text valor("+"+std::to_string(cura),Interface::fonte_interface(),14);
    valor.setPosition(corpo.getPosition()+sf::Vector2f(0,-18));
    valor.setFillColor(cura<=5?sf::Color(220,209,151):sf::Color(175,235,186));
    valor.setOutlineColor(sf::Color::Black);valor.setOutlineThickness(1);
    pGG->get_Janela()->draw(valor);
}
}
