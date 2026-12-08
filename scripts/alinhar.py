"""Gera a timeline do vídeo (cenas, cortes de câmera, palavras e blocos de legenda).

    python scripts/alinhar.py <projeto>              # com a narração: tempos reais
    python scripts/alinhar.py <projeto> --estimar    # sem narração: tempos estimados, para desenhar antes
    python scripts/alinhar.py <projeto> --estimar --bipes   # idem, com um bipe por palavra na prévia
    python scripts/alinhar.py <projeto> --fonte-legenda fontes/X.ttf   # divide a legenda pela largura real

Com narração, usa <projeto>/audio/palavras.json (transcrever.py) e a própria narração:
  1. casa as palavras do roteiro com as do Whisper por programação dinâmica (o texto certo vem do
     roteiro; o tempo vem do áudio). Palavras sem par recebem tempo interpolado.
  2. corrige o início de palavras em que o Whisper colou a pausa anterior (medindo a energia do áudio).
  3. corta cada troca de cena no MEIO do silêncio real (ffmpeg silencedetect) entre a última palavra de
     uma cena e a primeira da próxima. Nunca na borda de uma palavra.

Gera <projeto>/audio/timeline.json, <projeto>/timeline.js e <projeto>/audio/previa.wav.
Tempos em segundos do VÍDEO: tempo do vídeo = tempo da narração + respiro inicial.
"""
import argparse
import difflib
import json
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import (achar_narracao, carregar_audio, carregar_extras, erro, escrever_timeline, ler_roteiro,
                   limpa, mixar_previa, normalizador, salvar_wav, silencios)

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("projeto")
ap.add_argument("--estimar", action="store_true", help="sem narração: estima os tempos pelo texto")
ap.add_argument("--bipes", action="store_true", help="com --estimar: prévia com um bipe por palavra")
ap.add_argument("--ritmo", type=float, default=1.0, help="com --estimar: >1 fala mais rápida")
ap.add_argument("--respiro", type=float, default=1.2, help="segundos de imagem antes da primeira palavra")
ap.add_argument("--cauda", type=float, default=1.2, help="segundos de imagem depois da última palavra")
ap.add_argument("--fps", type=int, default=30)
ap.add_argument("--max-palavras", type=int, default=3, help="palavras por bloco de legenda")
ap.add_argument("--max-letras", type=int, default=21, help="caracteres por bloco de legenda")
ap.add_argument("--fonte-legenda", help="arquivo .ttf da legenda; com ele, os blocos são divididos pela largura real")
ap.add_argument("--tamanho-legenda", type=float, default=76, help="tamanho da fonte da legenda (px)")
ap.add_argument("--espacamento-legenda", type=float, default=0, help="letter-spacing da legenda (px por letra)")
ap.add_argument("--largura-legenda", type=float, default=740,
                help="largura máxima da legenda (px); padrão para 1080 de largura: 1080 - 2*164 - 12 de folga")
ap.add_argument("--sem-palavra-curta", action="store_true",
                help="não leva a palavra curta do fim para o bloco seguinte (idiomas fora pt/en)")
ap.add_argument("--idioma", default="pt")
ap.add_argument("--ruido", type=float, default=-38, help="dB abaixo do qual conta como silêncio")
ap.add_argument("--silencio-min", type=float, default=0.35, help="duração mínima de um silêncio (s)")
args = ap.parse_args()
P = args.projeto

cenas = ler_roteiro(os.path.join(P, "roteiro.txt"))
S = [(k, w) for k, c in enumerate(cenas) for w in c["palavras"]]          # (índice da cena, palavra)
idx = [[q for q, (k, _) in enumerate(S) if k == c] for c in range(len(cenas))]
n = len(S)
st, en = [None] * n, [None] * n
interpoladas = []

if args.estimar:
    # ~14 caracteres por segundo, pausas em pontuação, 0,9 s entre cenas
    t = 0.0
    for k in range(len(cenas)):
        if k:
            t += 0.9 / args.ritmo
        for q in idx[k]:
            w = S[q][1]["p"]
            d = (0.10 + 0.065 * len(limpa(w))) / args.ritmo
            st[q], en[q] = t, t + d
            t += d + 0.08 / args.ritmo
            if w[-1] in ",;":
                t += 0.25 / args.ritmo
            elif w[-1] in ".!?:…":
                t += 0.45 / args.ritmo
    total_audio = en[-1] + 0.3
    cortes = [0.0] + [(en[idx[k][-1]] + st[idx[k + 1][0]]) / 2 for k in range(len(cenas) - 1)] + [total_audio]
    fonte = "estimativa"
else:
    narr = achar_narracao(P)
    pj = os.path.join(P, "audio", "palavras.json")
    if not narr:
        erro("sem narração em audio/. Use --estimar para trabalhar antes da narração.")
    if not os.path.exists(pj):
        erro("audio/palavras.json não existe. Rode antes: python scripts/transcrever.py <projeto>")
    ws = json.load(open(pj, encoding="utf-8"))
    norm = normalizador(args.idioma, carregar_extras(P))
    a = [norm(w["p"]) for _, w in S]
    b = [norm(x["w"]) for x in ws]

    def sim(x, y):
        return 1.0 if x == y else difflib.SequenceMatcher(None, x, y).ratio()

    # programação dinâmica (alinhamento global com lacunas)
    m, gap = len(b), -0.6
    D = np.zeros((n + 1, m + 1))
    Pm = np.zeros((n + 1, m + 1), dtype=np.int8)
    D[1:, 0] = gap * np.arange(1, n + 1); Pm[1:, 0] = 1
    D[0, 1:] = gap * np.arange(1, m + 1); Pm[0, 1:] = 2
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            sc = sim(a[i - 1], b[j - 1])
            sc = sc * 2 - 1 if sc > 0.6 else -1
            op = ((D[i - 1, j - 1] + sc, 0), (D[i - 1, j] + gap, 1), (D[i, j - 1] + gap, 2))
            D[i, j], Pm[i, j] = max(op)
    i, j, par = n, m, {}
    while i > 0 or j > 0:
        p = Pm[i, j]
        if i > 0 and j > 0 and p == 0:
            if sim(a[i - 1], b[j - 1]) > 0.6:
                par[i - 1] = j - 1
            i, j = i - 1, j - 1
        elif i > 0 and (j == 0 or p == 1):
            i -= 1
        else:
            j -= 1
    for q, jj in par.items():
        st[q], en[q] = ws[jj]["s"], ws[jj]["e"]
    q = 0
    while q < n:                                   # interpola as que ficaram sem par
        if st[q] is None:
            q0 = q
            while q < n and st[q] is None:
                q += 1
            esq = en[q0 - 1] if q0 > 0 else 0.0
            dir_ = st[q] if q < n else ws[-1]["e"]
            passo = (dir_ - esq) / (q - q0)
            for r in range(q - q0):
                st[q0 + r], en[q0 + r] = esq + r * passo, esq + (r + 1) * passo - 0.02
                interpoladas.append(S[q0 + r][1]["p"])
        else:
            q += 1

    # o Whisper às vezes cola a pausa no começo da palavra: empurra o início até a voz começar de fato
    au = carregar_audio(narr)
    total_audio = len(au) / 16000
    h = 320                                                    # janelas de 20 ms
    rms = np.sqrt(np.convolve(au ** 2, np.ones(h) / h, mode="same")[::h])
    db = 20 * np.log10(1e-6 + rms)
    for q in range(n):
        f0, f1 = int(st[q] / 0.02), int((en[q] + 0.1) / 0.02)
        trecho = db[f0:f1]
        corrida, fim_corrida = 0, None
        for k, quieto in enumerate(trecho < -45):
            corrida = corrida + 1 if quieto else 0
            if corrida >= 8 and k - corrida + 1 <= 10:       # ≥0,16 s de silêncio logo no início da palavra
                fim_corrida = k
        if fim_corrida is not None:
            resto = trecho[fim_corrida:]
            on = int(np.argmax(resto > -40))
            if resto[on] > -40:
                st[q] = min((f0 + fim_corrida + on) * 0.02, en[q] - 0.08)

    # cortes de cena no meio do silêncio real
    SIL = silencios(narr, args.ruido, args.silencio_min)
    cortes = [0.0]
    for k in range(len(cenas) - 1):
        ult, pri = idx[k][-1], idx[k + 1][0]
        cand = [(s0, s1) for s0, s1 in SIL if s1 > en[ult] - 0.05 and s0 < st[pri] + 1.0 and s0 > st[ult]]
        if cand:
            s0, s1 = max(cand, key=lambda x: x[1] - x[0])
            en[ult] = min(en[ult], s0 + 0.05)
            st[pri] = max(st[pri], s1 - 0.02)
            cortes.append((s0 + s1) / 2)
        else:
            print(f"aviso: sem silêncio claro entre {cenas[k]['id']} e {cenas[k + 1]['id']}; corte entre as palavras")
            cortes.append((en[ult] + st[pri]) / 2)
    cortes.append(total_audio)                                  # o último trecho nunca é aparado
    fonte = "narracao"
    print(f"roteiro {n} palavras | whisper {m} | casadas {len(par)}")

# ---------- timeline no tempo do vídeo ----------
R = args.respiro
dur = round(total_audio + R + args.cauda, 3)
tl_cenas = []
for k, c in enumerate(cenas):
    ini = 0.0 if k == 0 else cortes[k] + R
    fim = dur if k == len(cenas) - 1 else cortes[k + 1] + R
    tl_cenas.append({"id": c["id"], "nome": c["nome"], "inicio": round(ini, 3), "fim": round(fim, 3)})
palavras = [{"p": w["p"], "i": round(st[q] + R, 3), "f": round(en[q] + R, 3), "cena": cenas[k]["id"]}
            for q, (k, w) in enumerate(S)]
planos = sorted(round(max(tl_cenas[k]["inicio"], st[q] + R - 0.12), 3) for q, (k, w) in enumerate(S) if w["corte"])

_fonte = []
def largura(txt):
    """Largura do texto na fonte da legenda; 0 sem fonte (vale só a regra de letras)."""
    if not args.fonte_legenda:
        return 0
    if not _fonte:
        from PIL import ImageFont
        _fonte.append(ImageFont.truetype(args.fonte_legenda, args.tamanho_legenda))
    return _fonte[0].getlength(txt) + args.espacamento_legenda * len(txt)

def curta(w):
    """Palavra curta que não deve fechar um bloco: 'e', 'com', 'o', 'de', 'a', 'the', 'of'..."""
    return w == w.lower() and len(re.sub(r"[^\w]", "", w)) <= 3 and w[-1:].isalpha()

legendas = []
for k in range(len(cenas)):
    bloco = []
    for q in idx[k]:
        texto = " ".join(palavras[x]["p"] for x in bloco + [q])
        larga = largura(texto) > args.largura_legenda
        pont = bool(bloco) and palavras[bloco[-1]]["p"][-1] in ",.;:!?…"
        if bloco and (len(bloco) >= args.max_palavras or len(texto) > args.max_letras or larga or pont):
            leva = []
            # dividido só pela largura: a palavra curta do fim vai junto para o bloco seguinte
            so_largura = larga and not pont and len(bloco) < args.max_palavras and len(texto) <= args.max_letras
            if so_largura and len(bloco) >= 2 and not args.sem_palavra_curta and curta(palavras[bloco[-1]]["p"]):
                leva = [bloco.pop()]
            legendas.append(bloco)
            bloco = leva
        bloco.append(q)
    legendas.append(bloco)
legendas = [{"palavras": b, "i": palavras[b[0]]["i"], "f": palavras[b[-1]]["f"], "cena": palavras[b[0]]["cena"]}
            for b in legendas]

tl = {"fonte": fonte, "duracao": dur, "fps": args.fps, "respiro": {"inicio": R, "fim": args.cauda},
      "cenas": tl_cenas, "planos": planos, "palavras": palavras, "legendas": legendas}
escrever_timeline(P, tl)

if args.estimar and args.bipes:
    sr = 48000
    y = np.zeros(int(dur * sr), np.float32)
    u = np.arange(int(0.06 * sr)) / sr
    bip = 0.25 * np.sin(2 * np.pi * 1400 * u) * np.exp(-u / 0.012)
    sino = 0.15 * np.sin(2 * np.pi * 660 * np.arange(int(1.2 * sr)) / sr) * np.exp(-np.arange(int(1.2 * sr)) / sr / 0.35)
    for p in palavras:
        a0 = int(p["i"] * sr); y[a0:a0 + len(bip)] += bip[:len(y) - a0]
    for c in tl_cenas[1:]:
        a0 = int(c["inicio"] * sr); y[a0:a0 + len(sino)] += sino[:len(y) - a0]
    salvar_wav(os.path.join(P, "audio", "previa.wav"), y, sr)
elif not args.estimar:
    mixar_previa(P, tl)

for c in tl_cenas:
    print(f"{c['id']:>6}  {c['inicio']:7.2f} → {c['fim']:7.2f}  ({c['fim'] - c['inicio']:.2f} s)  {c['nome']}")
print(f"total {dur:.2f} s | {len(legendas)} blocos de legenda | {len(planos)} cortes de câmera | fonte: {fonte}")
if interpoladas:
    print("interpoladas (sem par no Whisper; confira no player):", interpoladas)
