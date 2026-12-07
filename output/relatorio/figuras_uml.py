#!/usr/bin/env python3
"""Figuras de UML do relatório: caixas de classe reais, recortadas do diagrama entregue em docs/uml.

É o mesmo esquema dos slides de UML da apresentação. O retângulo de cada classe é lido no SVG do diagrama
(docs/uml/svg) e a caixa é recortada do diagrama renderizado em alta resolução por .presentation-draft/uml_real.py.
Nada é redesenhado: atributos, métodos e visibilidades são os do diagrama entregue.

Uso (na raiz do repositório):  <python com Pillow> output/relatorio/figuras_uml.py
Grava em assets/: fig3-hierarquia.png, fig4-inimigos.png, fig5-listas.png, fig6-dao.png e fig7-estados.png.
"""
import importlib.util
from pathlib import Path

from PIL import Image

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
ASSETS = AQUI / 'assets'
_espec = importlib.util.spec_from_file_location('uml_real', RAIZ / '.presentation-draft' / 'uml_real.py')
uml = importlib.util.module_from_spec(_espec)
_espec.loader.exec_module(uml)

MARGEM = 8          # pixels naturais ao redor de cada caixa
ESPACO = 26         # pixels naturais entre caixas
P = 'Entidades.Entidades_Personagens_'
LARGURA_IMPRESSA = {'fig3-hierarquia': 16.0, 'fig4-inimigos': 14.0, 'fig5-listas': 16.0, 'fig6-dao': 11.3}


def caixa(imagem, caixas, nome):
    """Recorte da caixa de uma classe, com uma pequena margem."""
    x, y, w, h = caixas[nome]
    return imagem.crop((round(max(0, x - MARGEM) * uml.K), round(max(0, y - MARGEM) * uml.K),
                        round((x + w + MARGEM) * uml.K), round((y + h + MARGEM) * uml.K)))


def compor(linhas):
    """Empilha linhas de recortes sobre fundo branco, centrando cada linha, e devolve a imagem."""
    e = round(ESPACO * uml.K)
    largura = max(sum(p.width for p in linha) + e * (len(linha) - 1) for linha in linhas)
    altura = sum(max(p.height for p in linha) for linha in linhas) + e * (len(linhas) - 1)
    tela = Image.new('RGB', (largura, altura), 'white')
    y = 0
    for linha in linhas:
        x = (largura - (sum(p.width for p in linha) + e * (len(linha) - 1))) // 2
        for peca in linha:
            tela.paste(peca, (x, y))
            x += peca.width + e
        y += max(p.height for p in linha) + e
    return tela


def coluna(*pecas):
    """Pilha vertical de recortas, para usar como um único recorte em uma linha."""
    return compor([[p] for p in pecas])


def gravar(nome, tela):
    tela.save(ASSETS / f'{nome}.png', dpi=(uml.DPI, uml.DPI))
    natural = tela.width / uml.K
    escala = LARGURA_IMPRESSA[nome] / 2.54 * 96 / natural
    print(f'{nome}: {natural:.0f} x {tela.height / uml.K:.0f} natural | impressa a {LARGURA_IMPRESSA[nome]} cm -> '
          f'{tela.height / uml.K * escala / 96 * 2.54:.1f} cm de altura, letra de {13 * escala / 96 * 72:.1f} pt')


def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    with Image.open(uml.renderizar('02')) as im:
        personagens = im.convert('RGB')
    c = uml.caixas_svg('02')
    gravar('fig3-hierarquia', compor([[coluna(caixa(personagens, c, 'Nucleo.Ente'), caixa(personagens, c, P + 'Personagem')),
                                       caixa(personagens, c, 'Entidades.Entidades_Entidade'), caixa(personagens, c, P + 'Jogador')]]))
    gravar('fig4-inimigos', compor([[caixa(personagens, c, P + 'Inimigo'), caixa(personagens, c, P + 'Arqueiro')],
                                    [caixa(personagens, c, P + 'Zumbi'), caixa(personagens, c, P + 'Gigante')]]))

    with Image.open(uml.renderizar('07')) as im:
        listas = im.convert('RGB')
    c = uml.caixas_svg('07')
    gravar('fig5-listas', compor([[caixa(listas, c, 'Listas.Listas_Lista'), caixa(listas, c, 'Listas.Listas_Lista_Elemento'),
                                   caixa(listas, c, 'Listas.Listas_Lista_Iterador')]]))

    with Image.open(uml.renderizar('10')) as im:
        persistencia = im.convert('RGB')
    c = uml.caixas_svg('10')
    gravar('fig6-dao', compor([[coluna(caixa(persistencia, c, 'Persistencia.Persistencia_DaoPartida'),
                                        caixa(persistencia, c, 'Persistencia.Persistencia_DaoJson'),
                                        caixa(persistencia, c, 'Persistencia.Persistencia_DaoTexto')),
                                caixa(persistencia, c, 'Persistencia.Persistencia_Slots')]]))

    # diagrama de estados do Zumbi e do Gigante, inteiro
    imagem, recortes, _ = uml.particionar('24', 0.62)
    x0, y0, x1, y1 = recortes[0]
    estados = imagem.crop((round(x0 * uml.K), round(y0 * uml.K), round(x1 * uml.K), round(y1 * uml.K)))
    estados.save(ASSETS / 'fig7-estados.png', dpi=(uml.DPI, uml.DPI))
    escala = 16.0 / 2.54 * 96 / (x1 - x0)
    print(f'fig7-estados: {x1 - x0:.0f} x {y1 - y0:.0f} natural (diagrama inteiro) | impressa a 16 cm -> '
          f'{(y1 - y0) * escala / 96 * 2.54:.1f} cm de altura, letra de {14 * escala / 96 * 72:.1f} pt')


if __name__ == '__main__':
    main()
