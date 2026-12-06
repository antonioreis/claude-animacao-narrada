"""Cria um projeto novo a partir do modelo, já com uma timeline estimada para abrir no navegador.

    python scripts/novo_projeto.py <pasta-do-projeto>
"""
import os
import shutil
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)

if len(sys.argv) != 2:
    print(__doc__)
    sys.exit(1)
destino = sys.argv[1]
if os.path.exists(destino) and os.listdir(destino):
    print(f"ERRO: {destino} já existe e não está vazia")
    sys.exit(1)
shutil.copytree(os.path.join(RAIZ, "modelos", "projeto"), destino, dirs_exist_ok=True)
shutil.copy(os.path.join(RAIZ, "player", "player.js"), destino)
for pasta in ("audio", "saida"):
    os.makedirs(os.path.join(destino, pasta), exist_ok=True)
subprocess.run([sys.executable, os.path.join(AQUI, "alinhar.py"), destino, "--estimar", "--bipes"], check=True)
print(f"\nprojeto criado em {destino}")
print("1. escreva o roteiro em roteiro.txt e rode: python scripts/alinhar.py", destino, "--estimar")
print("2. abra index.html no navegador e desenhe as cenas em renderAt(t)")
