#pragma once
#include "arquivo.h"
#include <filesystem>

namespace Persistencia {

// DAO para snapshots de partida em formato textual versionado.
class DaoPartida {
public:
    virtual ~DaoPartida() = default;
    virtual Json ler(const std::filesystem::path& caminho) const = 0;
    virtual void salvar(const std::filesystem::path& caminho, const Json& dados) const = 0;
};

class DaoJson final : public DaoPartida {
public:
    Json ler(const std::filesystem::path& caminho) const override;
    void salvar(const std::filesystem::path& caminho, const Json& dados) const override;
};

class DaoTexto final : public DaoPartida {
public:
    Json ler(const std::filesystem::path& caminho) const override;
    void salvar(const std::filesystem::path& caminho, const Json& dados) const override;
};

// Leitura e escrita convenientes para código que não precisa manter o DAO.
Json ler_texto(const std::filesystem::path& caminho);
void escrever_texto(const std::filesystem::path& caminho, const Json& dados);

}
