#include "../Persistencia/pontos.h"
#include "../Recursos/catalogo.h"
#include "../Persistencia/ranking.h"
#include <algorithm>
#include <fstream>
#include <cmath>

namespace Persistencia {
namespace {
void validar(const Resultado& r) {
    if (r.id.empty() || r.id.size() > 128 || r.fase < 1 || r.fase > 2 ||
        r.jogadores < 1 || r.jogadores > 2 || r.nomes.size() != static_cast<std::size_t>(r.jogadores) ||
        !std::isfinite(r.segundos) || r.segundos <= 0 || r.segundos > 1e12)
        throw std::runtime_error("Resultado de ranking invalido.");
    for (const auto& nome : r.nomes) nome_valido(nome);
}
}
std::vector<Resultado> RepositorioRanking::ler() const {
    std::vector<Resultado> resultados;
    if (std::filesystem::exists(caminho)) {
        const auto dados = ler_json(caminho);
        if (inteiro(dados.at("versao"), 1, 1) != 1) throw std::runtime_error("Ranking incompativel.");
        if(dados.value("ciclo",std::string{})!="nova-jornada") return {};
        const auto& lista = dados.at("resultados");
        if (!lista.is_array() || lista.size() > 10000) throw std::runtime_error("Ranking muito grande.");
        for (const auto& j : lista) {
            Resultado r{j.at("id").get<std::string>(), inteiro(j.at("fase"), 1, 2),
                        inteiro(j.at("jogadores"), 1, 2), j.at("nomes").get<std::vector<std::string>>(),
                        numero(j.at("segundos"), 0, 1e12)};
            validar(r);
            resultados.push_back(std::move(r));
        }
    }
    return resultados;
}
std::vector<Resultado> RepositorioRanking::consultar(int fase, int jogadores) const {
    auto resultados = ler();
    resultados.erase(std::remove_if(resultados.begin(), resultados.end(), [=](const Resultado& r) {
        return r.fase != fase || r.jogadores != jogadores;
    }), resultados.end());
    // Empates mantem a ordem de registro.
    std::stable_sort(resultados.begin(), resultados.end(), [](const Resultado& a, const Resultado& b) {
        return CriterioTempo().precede({a.id,a.fase,a.jogadores,a.nomes,0,a.segundos,true},
                                      {b.id,b.fase,b.jogadores,b.nomes,0,b.segundos,true});
    });
    return resultados;
}
void RepositorioRanking::registrar(const Resultado& resultado) {
    validar(resultado);
    auto resultados = ler();
    for (const auto& r : resultados) if (r.id == resultado.id) return;
    if (resultados.size() >= 10000) throw std::runtime_error("Ranking atingiu o limite de registros.");
    resultados.push_back(resultado);
    Json dados = {{"ciclo","nova-jornada"},{"versao", 1}, {"resultados", Json::array()}};
    for (const auto& r : resultados)
        dados["resultados"].push_back({{"id", r.id}, {"fase", r.fase}, {"jogadores", r.jogadores},
                                      {"nomes", r.nomes}, {"segundos", r.segundos}});
    escrever_json(caminho, dados);
}
}
