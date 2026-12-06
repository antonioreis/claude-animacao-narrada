"""Junta o vídeo mudo com a narração e o ambiente.

    python scripts/montar.py <projeto> [--saida saida/final.mp4] [--volume-ambiente 0.55]

Narração deslocada pelo respiro inicial (adelay), ambiente por baixo, amix sem normalizar (o volume de
cada faixa fica como você definiu), limitador em 0,95 para não estourar, AAC 192k. O vídeo é copiado
sem recodificar.
"""
import argparse
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import achar_narracao, erro, exigir_ffmpeg, ler_timeline

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("projeto")
ap.add_argument("--video", default=None, help="padrão: <projeto>/saida/video_mudo.mp4")
ap.add_argument("--saida", default=None, help="padrão: <projeto>/saida/final.mp4")
ap.add_argument("--volume-ambiente", type=float, default=0.55)
ap.add_argument("--volume-narracao", type=float, default=1.0)
args = ap.parse_args()

exigir_ffmpeg()
P = args.projeto
tl = ler_timeline(P)
video = args.video or os.path.join(P, "saida", "video_mudo.mp4")
saida = args.saida or os.path.join(P, "saida", "final.mp4")
if not os.path.exists(video):
    erro(f"vídeo não encontrado: {video} (rode render.py)")
narr = achar_narracao(P)
amb = os.path.join(P, "audio", "ambiente.wav")

entradas, filtros, rot = ["-i", video], [], []
if narr:
    d = int(round(tl["respiro"]["inicio"] * 1000))
    entradas += ["-i", narr]
    filtros.append(f"[{len(rot) + 1}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
                   f"volume={args.volume_narracao},adelay={d}:all=1[n]")
    rot.append("[n]")
else:
    print("aviso: sem narração em audio/; o vídeo sai só com o ambiente")
if os.path.exists(amb):
    entradas += ["-i", amb]
    filtros.append(f"[{len(rot) + 1}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={args.volume_ambiente}[b]")
    rot.append("[b]")
dur = f"{tl['duracao']:.3f}"
cmd = ["ffmpeg", "-y", "-loglevel", "error", *entradas]
if rot:
    juntar = f"amix=inputs={len(rot)}:normalize=0:duration=longest," if len(rot) > 1 else ""
    fc = ";".join(filtros) + ";" + "".join(rot) + juntar + "alimiter=limit=0.95,apad[out]"
    cmd += ["-filter_complex", fc, "-map", "0:v", "-map", "[out]", "-c:a", "aac", "-b:a", "192k"]
else:
    cmd += ["-map", "0:v"]
cmd += ["-c:v", "copy", "-t", dur, "-movflags", "+faststart", saida]
os.makedirs(os.path.dirname(os.path.abspath(saida)), exist_ok=True)
subprocess.run(cmd, check=True)
print(f"pronto: {saida} ({dur} s)")
