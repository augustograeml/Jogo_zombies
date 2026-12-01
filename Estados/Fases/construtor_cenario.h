#pragma once
#include "../../Listas/listaEntidades.h"
#include <string>
namespace Estados::Fases {
namespace LimitesGeracao {
inline constexpr int inimigos_extras_fase1_min = 1;
inline constexpr int inimigos_extras_fase1_max = 8;
inline constexpr int inimigos_extras_fase2_min = 2;
inline constexpr int inimigos_extras_fase2_max = 10;
inline constexpr int obstaculos_extras_fase1_min = 1;
inline constexpr int obstaculos_extras_fase1_max = 6;
inline constexpr int obstaculos_extras_fase2_min = 2;
inline constexpr int obstaculos_extras_fase2_max = 8;
}
// A leitura/legenda do mapa nao pertence ao loop da partida.
class ConstrutorCenario {
public:
    static void obstaculos(const std::string& caminho, Listas::ListaEntidade& destino);
    static void inimigos(const std::string& caminho, Listas::ListaEntidade& destino);
    // Variantes usadas ao iniciar uma nova partida. Os marcadores do mapa
    // continuam sendo a fonte das posições, mas a quantidade opcional é
    // sorteada dentro dos limites definidos pela fase.
    static void obstaculos(const std::string& caminho, Listas::ListaEntidade& destino, int fase);
    static void inimigos(const std::string& caminho, Listas::ListaEntidade& destino, int fase);
};
}
