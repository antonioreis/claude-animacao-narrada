"""Som ambiente sintetizado (numpy), com cada efeito preso às palavras da narração.

    python scripts/ambiente.py <projeto>

Lê   <projeto>/som.json e audio/timeline.json
Gera <projeto>/audio/ambiente.wav e atualiza audio/previa.wav (narração + ambiente) para o player.

som.json (os comentários // abaixo são só explicação; JSON não aceita comentários)
{
  "camadas": [                                   // sons contínuos, com entrada e saída suaves
    {"tipo": "ruido", "de": "s1", "ate": "fim", "volume": 0.05, "cor": "marrom", "passa_baixa": 400},
    {"tipo": "vento", "de": "s2:ladeira", "ate": "s3", "volume": 0.15},
    {"tipo": "zumbido", "de": "s3", "ate": "s4:fim", "volume": 0.04, "freq": 60}
  ],
  "eventos": [                                   // sons pontuais
    {"tipo": "batida", "em": "s3:fechada", "volume": 0.6},
    {"tipo": "passo", "em": "s2:descia", "repetir": 8, "intervalo": 0.42, "volume": 0.3}
  ]
}

Referências de tempo ("de", "ate", "em"):
  número em segundos · "inicio" · "fim" · "s2" (início da cena) · "s2:fim" (fim da cena)
  "s2:palavra" (início da palavra) · "s2:palavra:fim" (fim dela) · "s2:palavra#2" (2ª ocorrência)
  Todos aceitam "atraso": segundos a somar (pode ser negativo).

Tipos de camada: ruido (cor branco|rosa|marrom, passa_baixa, passa_alta), vento, chiado, zumbido (freq),
grave (freq, padrão 41 Hz). Tipos de evento: batida, passo, bipe, sino, estalo (todos com volume; bipe e
sino aceitam freq; estalo aceita dur). Camadas aceitam "fade" (s, padrão 0,6).
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import erro, ler_timeline, limpa, mixar_previa, salvar_wav

SR = 48000

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("projeto")
ap.add_argument("--volume-ambiente", type=float, default=0.55, help="volume do ambiente na prévia")
ap.add_argument("--semente", type=int, default=7)
args = ap.parse_args()

tl = ler_timeline(args.projeto)
cam = os.path.join(args.projeto, "som.json")
if not os.path.exists(cam):
    erro("som.json não encontrado no projeto")
cfg = json.load(open(cam, encoding="utf-8"))
DUR = tl["duracao"]
N = int(DUR * SR)
rng = np.random.default_rng(args.semente)
CENA = {c["id"]: c for c in tl["cenas"]}


def tempo(ref, atraso=0.0):
    if isinstance(ref, (int, float)):
        return float(ref) + atraso
    if ref == "inicio":
        return atraso
    if ref == "fim":
        return DUR + atraso
    partes = ref.split(":")
    c = CENA.get(partes[0])
    if not c:
        erro(f"cena desconhecida em som.json: {ref}")
    if len(partes) == 1:
        return c["inicio"] + atraso
    if partes[1] == "fim" and len(partes) == 2:
        return c["fim"] + atraso
    alvo, _, nth = partes[1].partition("#")
    nth, k = int(nth or 1), 0
    for p in tl["palavras"]:
        if p["cena"] == c["id"] and limpa(p["p"]) == limpa(alvo):
            k += 1
            if k == nth:
                return (p["f"] if len(partes) > 2 and partes[2] == "fim" else p["i"]) + atraso
    erro(f"palavra não encontrada em som.json: {ref}")


def ruido_colorido(n, cor="rosa", passa_baixa=None, passa_alta=None):
    """Ruído moldado no domínio da frequência: branco (plano), rosa (1/f) ou marrom (1/f²)."""
    X = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    expo = {"branco": 0.0, "rosa": 0.5, "marrom": 1.0}.get(cor, 0.5)
    g = 1 / np.maximum(f, 20) ** expo
    if passa_baixa:
        g /= np.sqrt(1 + (f / passa_baixa) ** 4)
    if passa_alta:
        g /= np.sqrt(1 + (passa_alta / np.maximum(f, 1)) ** 4)
    y = np.fft.irfft(X * g, n)
    return y / (np.sqrt(np.mean(y ** 2)) + 1e-9) * 0.25


def lento(n, freq, prof):
    """Modulação lenta de amplitude (0..1)."""
    t = np.arange(n) / SR
    return 1 - prof + prof * (0.5 + 0.5 * np.sin(2 * np.pi * freq * t + rng.uniform(0, 6.28)))


def camada(c, n):
    t = np.arange(n) / SR
    tp = c["tipo"]
    if tp == "ruido":
        return ruido_colorido(n, c.get("cor", "rosa"), c.get("passa_baixa"), c.get("passa_alta"))
    if tp == "vento":
        return ruido_colorido(n, "rosa", 900, 80) * lento(n, 0.11, 0.6) * lento(n, 0.37, 0.3)
    if tp == "chiado":
        return ruido_colorido(n, "branco", 6500, 1800) * lento(n, 0.5, 0.15)
    if tp == "zumbido":
        f0 = c.get("freq", 60)
        return 0.3 * sum(np.sin(2 * np.pi * f0 * h * t) / h for h in (1, 2, 3, 4)) * lento(n, 0.2, 0.1)
    if tp == "grave":
        f0 = c.get("freq", 41)
        return 0.5 * np.sin(2 * np.pi * f0 * t) * lento(n, 0.07, 0.4) + 0.05 * ruido_colorido(n, "marrom", 120)
    erro(f"tipo de camada desconhecido: {tp}")


def evento(e):
    tp = e["tipo"]
    if tp == "batida":
        n = int(0.6 * SR); t = np.arange(n) / SR
        f = 80 * np.exp(-t / 0.08) + 45
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.12)
        y[:int(0.01 * SR)] += ruido_colorido(int(0.01 * SR), "branco") * 1.5
        return y
    if tp == "passo":
        n = int(0.09 * SR); t = np.arange(n) / SR
        return ruido_colorido(n, "rosa", 1800, 120) * 3 * np.exp(-t / 0.018)
    if tp == "bipe":
        n = int(0.12 * SR); t = np.arange(n) / SR
        return np.sin(2 * np.pi * e.get("freq", 1000) * t) * np.minimum(1, (n - np.arange(n)) / (0.02 * SR))
    if tp == "sino":
        n = int(2.0 * SR); t = np.arange(n) / SR; f0 = e.get("freq", 660)
        return sum(a * np.sin(2 * np.pi * f0 * r * t) * np.exp(-t / d) for a, r, d in
                   ((1, 1, 0.8), (0.5, 2.76, 0.4), (0.25, 5.4, 0.2)))
    if tp == "estalo":
        n = int(e.get("dur", 0.5) * SR)
        y = np.zeros(n)
        for _ in range(int(e.get("dur", 0.5) * 40)):
            k = rng.integers(0, max(1, n - 200))
            y[k:k + 200] += rng.uniform(-1, 1) * np.exp(-np.arange(200) / 25)
        return y
    erro(f"tipo de evento desconhecido: {tp}")


out = np.zeros(N)
for c in cfg.get("camadas", []):
    a = int(max(0, tempo(c.get("de", "inicio"), c.get("atraso", 0))) * SR)
    b = int(min(DUR, tempo(c.get("ate", "fim"), c.get("atraso_fim", 0))) * SR)
    if b <= a:
        continue
    y = camada(c, b - a) * c.get("volume", 0.1)
    fd = min(int(c.get("fade", 0.6) * SR), (b - a) // 2)
    if fd > 0:
        y[:fd] *= np.linspace(0, 1, fd); y[-fd:] *= np.linspace(1, 0, fd)
    out[a:b] += y
for e in cfg.get("eventos", []):
    t0 = tempo(e["em"], e.get("atraso", 0))
    for r in range(int(e.get("repetir", 1))):
        y = evento(e) * e.get("volume", 0.5)
        a = int((t0 + r * e.get("intervalo", 0.5)) * SR)
        if 0 <= a < N:
            m = min(len(y), N - a)
            out[a:a + m] += y[:m]

pico = np.max(np.abs(out)) if N else 0
if pico > 0.98:
    out *= 0.98 / pico
    print(f"aviso: ambiente passou do limite (pico {pico:.2f}); reduzido por igual")
salvar_wav(os.path.join(args.projeto, "audio", "ambiente.wav"), out, SR)
mixar_previa(args.projeto, tl, args.volume_ambiente)
print(f"ambiente {DUR:.2f} s · {len(cfg.get('camadas', []))} camadas · {len(cfg.get('eventos', []))} eventos")
