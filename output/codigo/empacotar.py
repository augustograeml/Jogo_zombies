#!/usr/bin/env python3
"""Monta o ZIP do código-fonte para a entrega.

Uso (na raiz do repositório): python3 output/codigo/empacotar.py

Vai para o ZIP tudo o que o Git rastreia, menos o que não é fonte do jogo: o
executável antigo, arquivos de estado deixados por execuções antigas, os
materiais de outra disciplina e as artes antigas que o README diz não entrar
nos pacotes. Pastas não rastreadas (.git, build, saves, rascunhos) não entram.
"""
import subprocess
import sys
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
DESTINO = RAIZ / 'entrega' / 'Zombies_CodigoFonte.zip'
PASTA = 'Zombies_CodigoFonte'
EXCLUIR = (
    'prog.exe',          # executável antigo do repositório
    'estado_atual.txt',  # estado deixado por uma execução antiga
    'inimigos.json',
    'jogador.json',
    'Adicionais/',       # modelo de outra disciplina e UML de uma versão antiga
    'Design/imagens/legacy/',  # artes antigas: ficam no Git, não nos pacotes (README)
)


def excluido(arquivo):
    return any(arquivo == e or (e.endswith('/') and arquivo.startswith(e)) for e in EXCLUIR)


def principal():
    pendentes = subprocess.check_output(['git', 'status', '--porcelain', '--untracked-files=no'], cwd=RAIZ).decode()
    if pendentes:
        sys.exit('Há alterações rastreadas sem commit; commit ou descarte antes de empacotar:\n' + pendentes)
    rastreados = subprocess.check_output(['git', 'ls-files', '-z'], cwd=RAIZ).decode().split('\0')
    arquivos = sorted(a for a in rastreados if a and not excluido(a))
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(DESTINO, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for a in arquivos:
            z.write(RAIZ / a, f'{PASTA}/{a}')
    commit = subprocess.check_output(['git', 'rev-parse', '--short', 'HEAD'], cwd=RAIZ).decode().strip()
    print(f'{DESTINO} | {len(arquivos)} arquivos | {DESTINO.stat().st_size / 1e6:.1f} MB | commit {commit}')


if __name__ == '__main__':
    principal()
