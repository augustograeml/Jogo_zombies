#include "../Persistencia/dao_texto.h"
#include <fstream>
#include <sstream>
#include <stdexcept>

namespace Persistencia {
namespace {
constexpr const char* cabecalho = "ZOMBIES-PARTIDA-TXT/1";
constexpr std::size_t limite = 8 * 1024 * 1024;
void escrever_atomico(const std::filesystem::path& caminho, const std::string& conteudo) {
    auto temporario = caminho; temporario += ".tmp";
    try {
        std::ofstream arquivo(temporario, std::ios::binary | std::ios::trunc);
        if (!arquivo) throw std::runtime_error("Nao foi possivel criar o arquivo TXT temporario.");
        arquivo << conteudo; arquivo.flush();
        if (!arquivo) throw std::runtime_error("Falha ao gravar o arquivo TXT.");
        arquivo.close();
        if (!arquivo) throw std::runtime_error("Falha ao fechar o arquivo TXT.");
        std::filesystem::rename(temporario, caminho);
    } catch (...) {
        std::error_code erro; std::filesystem::remove(temporario, erro); throw;
    }
}
}

Json DaoJson::ler(const std::filesystem::path& caminho) const { return ler_json(caminho); }
void DaoJson::salvar(const std::filesystem::path& caminho, const Json& dados) const { escrever_json(caminho, dados); }
Json DaoTexto::ler(const std::filesystem::path& caminho) const {
    std::ifstream arquivo(caminho, std::ios::binary | std::ios::ate);
    if (!arquivo) throw std::runtime_error("Arquivo TXT nao encontrado: " + caminho.string());
    const auto tamanho = arquivo.tellg();
    if (tamanho < 0 || static_cast<std::size_t>(tamanho) > limite) throw std::runtime_error("Arquivo TXT excede o limite de 8 MB.");
    arquivo.seekg(0);
    std::string linha; std::getline(arquivo, linha);
    if (linha != cabecalho) throw std::runtime_error("Cabecalho do arquivo TXT invalido.");
    Json resultado = Json::object();
    bool encontrou = false;
    while (std::getline(arquivo, linha)) {
        if (linha.empty()) continue;
        const auto separador = linha.find('=');
        if (separador == std::string::npos || separador == 0)
            throw std::runtime_error("Linha TXT invalida.");
        const auto chave = linha.substr(0, separador);
        if (resultado.contains(chave)) throw std::runtime_error("Chave TXT repetida.");
        try { resultado[chave] = Json::parse(linha.substr(separador + 1)); }
        catch (const std::exception& erro) {
            throw std::runtime_error(std::string("Valor TXT invalido: ") + erro.what());
        }
        encontrou = true;
    }
    if (!encontrou) throw std::runtime_error("Snapshot TXT vazio.");
    return resultado;
}

void DaoTexto::salvar(const std::filesystem::path& caminho, const Json& dados) const {
    std::ostringstream texto;
    texto << cabecalho << '\n';
    for (const auto& item : dados.items()) {
        if (item.key().find_first_of("=\r\n") != std::string::npos)
            throw std::runtime_error("Chave TXT invalida.");
        texto << item.key() << '=' << item.value().dump() << '\n';
    }
    const auto conteudo = texto.str();
    if (conteudo.size() > limite) throw std::runtime_error("Salvamento TXT muito grande.");
    escrever_atomico(caminho, conteudo);
}
Json ler_texto(const std::filesystem::path& caminho) { return DaoTexto{}.ler(caminho); }
void escrever_texto(const std::filesystem::path& caminho, const Json& dados) { DaoTexto{}.salvar(caminho, dados); }
}
