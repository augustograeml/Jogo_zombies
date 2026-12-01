#include "../Persistencia/slots.h"
#include <stdexcept>
namespace Persistencia {
Slots& Slots::instancia() { static Slots unica; return unica; }
void Slots::selecionar(int numero) {
    if (numero < 1 || numero > 3) throw std::runtime_error("Slot deve estar entre 1 e 3.");
    atual = numero;
}
std::filesystem::path Slots::caminho_json(int numero) const {
    return pasta / (numero == 1 ? "partida.json" : "partida-slot" + std::to_string(numero) + ".json");
}
namespace {
std::filesystem::path caminho_texto(const std::filesystem::path& pasta, int numero) {
    return pasta / (numero == 1 ? "partida.txt" : "partida-slot" + std::to_string(numero) + ".txt");
}
}
std::filesystem::path Slots::caminho(int numero) const {
    if (formato == Formato::Json) return caminho_json(numero);
    return caminho_texto(pasta, numero);
}
const DaoPartida& Slots::dao() const {
    static DaoJson json;
    static DaoTexto texto;
    return formato == Formato::Json
        ? static_cast<const DaoPartida&>(json)
        : static_cast<const DaoPartida&>(texto);
}
bool Slots::possui_salvo() const {
    return std::filesystem::exists(caminho_json(atual)) || std::filesystem::exists(caminho_texto(pasta, atual));
}
void Slots::validar(const Json& j) const {
    if (j.at("formato") != "zombies-partida") throw std::runtime_error("Formato de partida invalido.");
    inteiro(j.at("versao"), 1, 2);
    const int fase = inteiro(j.at("fase"), 1, 2), jogadores = inteiro(j.at("numero_jogadores"), 1, 2);
    if (inteiro(j.at("estado"), 6, 9) != 6 + (fase - 1) * 2 + jogadores - 1)
        throw std::runtime_error("Estado e categoria da partida inconsistentes.");
    numero(j.at("passos"), 0, 6e13);
    numero(j.value("passos_anteriores", Json(0)), 0, 6e13);
    numero(j.at("acumulador"), 0, 0.25);
    const auto id = j.at("partida_id").get<std::string>();
    if (id.empty() || id.size() > 128) throw std::runtime_error("Identificador de partida invalido.");
    j.at("finalizada").get<bool>();
    j.at("vitoria").get<bool>();
    j.at("ranking_registrado").get<bool>();
    if (!j.at("aleatorio").is_string()) throw std::runtime_error("Estado aleatorio ausente.");
    for (const auto* lista : {"jogadores", "inimigos", "obstaculos"})
        if (!j.at(lista).is_array() || j.at(lista).size() > 10000)
            throw std::runtime_error("Lista de entidades invalida.");
    if (j.at("jogadores").size() != static_cast<std::size_t>(jogadores))
        throw std::runtime_error("Quantidade de jogadores invalida.");
    if (validador) validador(j);
}
void Slots::salvar(const Json& dados) {
    validar(dados);
    const auto destino = caminho_atual();
    if (std::filesystem::exists(destino)) {
        // Nunca substitui silenciosamente um slot corrompido nem seu backup valido.
        const auto anterior = dao().ler(destino);
        validar(anterior);
        dao().salvar(destino.string() + ".bak", anterior);
    }
    dao().salvar(destino, dados);
}
Json Slots::ler() const {
    const auto preferido = caminho_atual();
    const auto alternativo = formato == Formato::Json ? caminho_texto(pasta, atual) : caminho_json(atual);
    try { auto j = dao().ler(preferido); validar(j); return j; }
    catch (...) {
        if (!std::filesystem::exists(preferido) && std::filesystem::exists(alternativo)) {
            auto j = formato == Formato::Json
                ? DaoTexto{}.ler(alternativo)
                : DaoJson{}.ler(alternativo);
            validar(j); return j;
        }
        throw;
    }
}
Json Slots::recuperar() {
    auto destino = caminho_atual();
    auto backup = destino.string() + ".bak";
    static DaoJson json;
    static DaoTexto texto;
    const DaoPartida* dao_backup = &dao();
    const auto backup_alternativo = (formato == Formato::Json ? caminho_texto(pasta, atual) : caminho_json(atual)).string() + ".bak";
    if (!std::filesystem::exists(backup) && std::filesystem::exists(backup_alternativo)) {
        backup = backup_alternativo;
        dao_backup = formato == Formato::Json ? static_cast<const DaoPartida*>(&texto) : static_cast<const DaoPartida*>(&json);
    }
    const auto dados = dao_backup->ler(backup);
    validar(dados);
    if (std::filesystem::exists(destino)) {
        std::filesystem::path preservado;
        unsigned indice = 1;
        do { preservado = destino.string() + ".corrompido-" + std::to_string(indice++); }
        while (std::filesystem::exists(preservado));
        // Copiar primeiro preserva o original mesmo se a substituicao posterior falhar.
        std::filesystem::copy_file(destino, preservado);
    }
    dao().salvar(destino, dados);
    return dados;
}
std::vector<ResumoSlot> Slots::listar() const {
    std::vector<ResumoSlot> lista;
    for (int i = 1; i <= 3; ++i) {
        ResumoSlot r; r.numero = i;
        try {
            auto arquivo_slot = caminho(i);
            const auto alternativo = formato == Formato::Json ? caminho_texto(pasta, i) : caminho_json(i);
            r.existe = std::filesystem::exists(arquivo_slot);
            if (!r.existe && std::filesystem::exists(alternativo)) arquivo_slot = alternativo, r.existe = true;
            if (r.existe) {
                auto j = (arquivo_slot == caminho_json(i) ? DaoJson{}.ler(arquivo_slot) : DaoTexto{}.ler(arquivo_slot)); validar(j);
                r.valido = true; r.fase = j.at("fase"); r.jogadores = j.at("numero_jogadores");
                r.segundos = (numero(j.at("passos"), 0, 6e13) + numero(j.value("passos_anteriores", Json(0)), 0, 6e13)) / 60.;
                r.finalizada = j.at("finalizada");
            }
        } catch (const std::exception& e) { r.erro = e.what(); }
        try {
            auto backup = caminho(i).string() + ".bak";
            const auto alternativo = (formato == Formato::Json ? caminho_texto(pasta, i) : caminho_json(i)).string() + ".bak";
            Json backup_dados;
            if (std::filesystem::exists(backup)) backup_dados = dao().ler(backup);
            else if (std::filesystem::exists(alternativo))
                backup_dados = formato == Formato::Json
                    ? DaoTexto{}.ler(alternativo)
                    : DaoJson{}.ler(alternativo);
            else throw std::runtime_error("backup ausente");
            validar(backup_dados);
            r.backup_disponivel = true;
        } catch (const std::exception&) {}
        lista.push_back(std::move(r));
    }
    return lista;
}
}
