//codigo reaproveitado do Peteco

#pragma once
#include "../Listas/listaEntidades.h"
#include "../Entidades/entidade.h"
#include <iostream>
#include <map>
#include <unordered_map>
#include <vector>
#include <cstdint>
#include <stdexcept>
using namespace std;

namespace Gerenciadores
{
    class Gerenciador_Colisoes
    {
        public:
            struct Estatisticas { std::uint64_t pares_teoricos=0, testes_obstaculos=0; double microssegundos=0; };
        private:
            Listas::ListaEntidade* obstaculos;
            Listas::ListaEntidade* jogadores;
            Listas::ListaEntidade* inimigos;

            bool grade_suja = true;
            bool usar_grade = true;
            std::vector<Entidades::Entidade*> ordem_obstaculos;
            std::unordered_map<Entidades::Entidade*, std::size_t> indices_obstaculos;
            std::map<std::pair<int,int>, std::vector<std::size_t>> grade;
            void construir_grade();
            std::vector<Entidades::Entidade*> candidatos(Entidades::Entidade* entidade);
            std::vector<Entidades::Entidade*> candidatos_apos(Entidades::Entidade*, Entidades::Entidade*);
            Estatisticas medidas;
        public:
            const Estatisticas& estatisticas() const { return medidas; }
            bool existe_solido(const sf::FloatRect& area);
            void ativar_grade(bool ativa) { usar_grade = ativa; }
            void invalidar_grade() { grade_suja = true; }
            Gerenciador_Colisoes();
            Gerenciador_Colisoes(Listas::ListaEntidade& obstaculos,
                                 Listas::ListaEntidade& jogadores,
                                 Listas::ListaEntidade& inimigos);
            ~Gerenciador_Colisoes() = default;

            void set_obstaculos(Listas::ListaEntidade* obs) {
                if (!obs) throw std::invalid_argument("Lista de obstaculos invalida.");
                if (obstaculos != obs) { obstaculos = obs; invalidar_grade(); }
            }
            void set_jogadores(Listas::ListaEntidade* jog) {
                if (!jog) throw std::invalid_argument("Lista de jogadores invalida.");
                jogadores = jog;
            }
            void set_inimigos(Listas::ListaEntidade* ini) {
                if (!ini) throw std::invalid_argument("Lista de inimigos invalida.");
                inimigos = ini;
            }

            void colisao_jogadores_obstaculos();
            void colisao_jogadores_inimigos();
            void colisao_inimigos_obstaculos();
            void colisao_jogadores_projeteis();
            void colisao_obstaculos_projeteis();
            void gerenciar_colisoes();
            
            int colidiu(Entidades::Entidade* e1, Entidades::Entidade* e2);

            bool get_inimigos_vivos();
            bool get_jogadores_vivos();
    };
}
