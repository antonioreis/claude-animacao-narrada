"""Tempos de cada palavra da narração com Whisper local (faster-whisper). Grátis e sem internet depois do
primeiro download do modelo.

    python scripts/transcrever.py <projeto> [--modelo small] [--idioma pt]

Lê   <projeto>/audio/narracao.(wav|mp3|m4a|flac|ogg)
Gera <projeto>/audio/palavras.json  → [{"w": "palavra", "s": início, "e": fim}, ...]

--modelo aceita um nome ("tiny", "base", "small", "medium", "large-v3") ou o caminho de uma pasta com o
modelo já convertido. Com um nome, o modelo é baixado na primeira vez (small ≈ 480 MB).
"""
import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import ALUCINACOES, achar_narracao, carregar_audio, erro

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("projeto")
ap.add_argument("--modelo", default=os.environ.get("WHISPER_MODELO", "small"))
ap.add_argument("--idioma", default="pt")
ap.add_argument("--dispositivo", default="cpu", help="cpu ou cuda")
ap.add_argument("--precisao", default="int8", help="int8 (CPU), float16 (GPU)")
args = ap.parse_args()

narr = achar_narracao(args.projeto)
if not narr:
    erro("coloque a narração em <projeto>/audio/narracao.wav (ou .mp3, .m4a...)")
try:
    from faster_whisper import WhisperModel
except ImportError:
    erro("faster-whisper não instalado: pip install -r requirements.txt")

t0 = time.time()
audio = carregar_audio(narr)                     # 16 kHz mono float32, decodificado pelo ffmpeg
print(f"áudio: {len(audio) / 16000:.1f} s")
modelo = WhisperModel(args.modelo, device=args.dispositivo, compute_type=args.precisao)
print(f"modelo carregado em {time.time() - t0:.1f} s; transcrevendo...", flush=True)
# condition_on_previous_text=False reduz repetições e frases inventadas em narração longa
segs, _ = modelo.transcribe(audio, language=args.idioma, word_timestamps=True, vad_filter=False,
                            condition_on_previous_text=False, beam_size=5)
palavras = [{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)} for sg in segs for w in sg.words]

saida = os.path.join(args.projeto, "audio", "palavras.json")
with open(saida, "w", encoding="utf-8") as f:
    json.dump(palavras, f, ensure_ascii=False, indent=0)
texto = " ".join(p["w"] for p in palavras)
print(f"{len(palavras)} palavras em {time.time() - t0:.1f} s → {saida}")
print(texto)
suspeitas = [a for a in ALUCINACOES if a in texto.lower()]
if suspeitas:
    print("\nATENÇÃO: o Whisper pode ter inventado texto em trecho sem fala:", suspeitas,
          "\nO alinhamento ignora palavras que não estão no roteiro, mas confira o fim do áudio.")
