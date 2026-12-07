#pragma once

#include "../Recursos/configuracao.h"

namespace Fisica {
// Forcas verticais por unidade de massa; +Y aponta para baixo no SFML.
struct ForcasVerticaisPlataforma {
    float peso;
    float reacao;

    constexpr float aceleracao() const { return peso + reacao; }
};

constexpr ForcasVerticaisPlataforma forcas_da_plataforma_fixa() {
    const float peso = Recursos::Configuracao::gravidade;
    return {peso, -peso};
}
}
