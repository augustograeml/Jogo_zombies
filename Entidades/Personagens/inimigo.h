#pragma once
namespace Persistencia { class Serializador; }
#include "../entidade.h"
#include "../projetil.h"
#include "personagem.h"
#include "../../Animacao/corrida.h"
#include "jogador.h"  // Compatibilidade com callers que incluem somente Inimigo.
#include "../../Logica/comportamento.h"
#include "../../Gerenciadores/gerenciador_colisoes.h"

namespace Entidades
{ 
    namespace Personagens
    {
        class Inimigo : public Personagem
        {
        friend class Persistencia::Serializador;
            protected:
                Gerenciadores::Gerenciador_Colisoes* terreno_percebido=nullptr; // Consulta derivada por passo, nao persistida.
                bool maldade;
                bool direcao;
                Animacao::Corrida animacao;
                    
            public:
                enum class Tipo { Zumbi, Arqueiro, Gigante };
                Inimigo(sf::Vector2f pos, sf::Vector2f vel);
                ~Inimigo() override = default;
                const Animacao::Estado& get_animacao() const { return animacao.obter(); }
                void restaurar_animacao(Animacao::Estado salvo) { animacao.restaurar(salvo); }
                void avancar_animacao() { if(vivo) { atualizar_reacao(); animacao.avancar(velocidade.x); } }
                void desenhar() override;
                sf::Vector2f getPosicao() const;
                void setPosicao(const sf::Vector2f& p);
                void mudar_direcao();

                void perceber_terreno(Gerenciadores::Gerenciador_Colisoes* terreno) { terreno_percebido=terreno; }
                void deslocar_com_apoio();
                virtual void perceber(const std::vector<Logica::Alvo>&) {}
                virtual Tipo tipo() const { return Tipo::Zumbi; }
                virtual bool bloqueia_visao() const { return false; }
                virtual int dano_colisao() const { return 20; }
                virtual bool disparou_no_passo() const { return false; }
                virtual void atualizar() = 0;
                virtual void mover() = 0;

                virtual std::vector<Projetil>* get_projeteis() {return nullptr;}

                virtual void executar() = 0;
                virtual void colidir(Entidade* pE, int a) = 0;
                virtual void atacar(Entidade* jg) = 0;

            };
        }
}
