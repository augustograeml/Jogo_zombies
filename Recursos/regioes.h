#pragma once
#include "catalogo.h"
#include <SFML/Graphics/Rect.hpp>
#include <fstream>
#include <iomanip>
#include <sstream>
namespace Recursos {
struct Regiao {int id;float inicio,fim;sf::Vector2f entrada;sf::FloatRect abrigo;std::string nome;};
inline std::vector<Regiao> regioes(int fase) {
    std::ifstream arquivo(caminho("Design/cenario/regioes_fase"+std::to_string(fase)+".txt"));
    if(!arquivo)throw std::runtime_error("Definicoes de regioes ausentes.");
    std::vector<Regiao> resultado;std::string linha;
    while(std::getline(arquivo,linha)) {
        if(linha.empty() || linha[0]=='#')continue;
        std::istringstream s(linha);Regiao r;
        if(!(s>>r.id>>r.inicio>>r.fim>>r.entrada.x>>r.entrada.y>>r.abrigo.left>>r.abrigo.top>>r.abrigo.width>>r.abrigo.height>>std::quoted(r.nome)) ||
           r.id!=int(resultado.size()) || r.fim<=r.inicio || r.abrigo.width<=0 || r.abrigo.height<100 ||
           r.abrigo.left<r.inicio || r.abrigo.left+r.abrigo.width>r.fim ||
           (!resultado.empty() && r.inicio!=resultado.back().fim))throw std::runtime_error("Regiao invalida.");
        resultado.push_back(r);
    }
    if(resultado.empty())throw std::runtime_error("Mapa sem regioes.");
    return resultado;
}
inline int identificar_regiao(float x,const std::vector<Regiao>& regioes) {
    for(const auto& r:regioes)if(x>=r.inicio && x<r.fim)return r.id;
    return x>=regioes.back().fim?regioes.back().id:regioes.front().id;
}
}
