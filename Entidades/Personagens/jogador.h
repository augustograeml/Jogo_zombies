#pragma once
namespace Persistencia { class Serializador; }
#include <SFML/Graphics.hpp>
#include "personagem.h"
#include "../../Recursos/balanceamento.h"
#include "../../Logica/entrada.h"
#include "../../Animacao/corrida.h"
#include "../../Logica/movimento.h"
#include "../../Gerenciadores/gerenciador_estados.h"

namespace Entidades
{
    namespace Personagens
    {
        class Jogador : public Personagem
        {
        friend class Persistencia::Serializador;
        protected:
            static Gerenciadores::Gerenciador_Estados* PGEstados;
            bool jogador2, leu_fase;
            float poder;
            std::string nome;
            double tempo;
            Animacao::Corrida animacao;
            Logica::EstadoMovimento movimento;
            Logica::Controle comando;
            unsigned progresso_reanimacao=0,reanimacoes=0;
            sf::Vector2f ultimo_apoio;
            bool tem_apoio=false;
            bool controles_solo = false; // Derivado do modo da fase, inclusive ao carregar.


        public:
            Jogador(sf::Vector2f pos, sf::Vector2f vel, bool jog2);
            ~Jogador();
            unsigned get_reanimacoes() const { return reanimacoes; }
            unsigned get_reanimacao() const { return progresso_reanimacao; }
            void socorrer(bool ativo) {
                using namespace Recursos::Balanceamento;
                if(vivo || reanimacoes>=max_reanimacoes) {progresso_reanimacao=0;return;}
                progresso_reanimacao=ativo?progresso_reanimacao+1:0;
                if(progresso_reanimacao>=reanimar_passos) {vivo=true;vida=vida_reanimado;protecao=protecao_reanimado;velocidade={0,0};progresso_reanimacao=0;++reanimacoes;}
            }
            void recuperar_corpo() {if(!vivo && tem_apoio)corpo.setPosition(ultimo_apoio);}
            void receber_comando(Logica::Controle c) { comando=c; }
            void set_controles_solo(bool solo) { controles_solo=solo; }
            bool get_controles_solo() const { return controles_solo; }

            const Logica::EstadoMovimento& get_movimento() const { return movimento; }
            void restaurar_movimento(Logica::EstadoMovimento salvo) { movimento = salvo; }
            void preparar_superficie() { movimento.gelo = false; }
            void pousar(bool gelo) {
                if(vivo) {ultimo_apoio=getPosicao();tem_apoio=true;}
                movimento.gelo = gelo; movimento.queda_ativa = false;
                movimento.origem_queda = getPosicao().y;
            }
            int consumir_dano_queda(int base) { return Logica::dano_queda(movimento, getPosicao().y, base); }
            void atualizar();
            void executar();
            void desenhar() override;
            const Animacao::Estado& get_animacao() const { return animacao.obter(); }
            void restaurar_animacao(Animacao::Estado salvo) { animacao.restaurar(salvo); }
            void colidir(Entidade* pE, int a);

            void set_tempo(double x) {tempo = x;}
            double get_tempo() {return tempo;}
            bool eh_jogador2() const {return jogador2;}

            void set_nome(std::string a)  {nome = a;}
            string get_nome(){return nome;}

            void tela_pause();

            void mover();
            void mover_jog2();
            // Entrada separada da leitura do teclado para ambos os jogadores.
            void mover_com_controles(bool esquerda, bool direita, bool pular, bool descer);
            void atacar(Entidade* jg);
            void salvar(std::ostringstream* entrada);
           
        };

    }

}
