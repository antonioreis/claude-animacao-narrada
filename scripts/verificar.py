"""Verificação final: transcreve o áudio do vídeo PRONTO e compara com o roteiro.

    python scripts/verificar.py <projeto> [--video saida/final.mp4] [--modelo small]

Confere: quantas palavras do roteiro foram ouvidas na ordem, onde o texto difere, se a fala termina
antes do fim do vídeo (folga) e se apareceu texto inventado pelo Whisper. Sai com código 1 se algo
precisa de atenção.
"""
import argparse
import difflib
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import ALUCINACOES, carregar_audio, carregar_extras, erro, ler_roteiro, normalizador

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("projeto")
ap.add_argument("--video", default=None, help="padrão: <projeto>/saida/final.mp4")
ap.add_argument("--modelo", default=os.environ.get("WHISPER_MODELO", "small"))
ap.add_argument("--idioma", default="pt")
ap.add_argument("--minimo", type=float, default=95.0, help="%% mínimo de palavras iguais")
ap.add_argument("--folga", type=float, default=0.3, help="folga mínima entre a última palavra e o fim (s)")
args = ap.parse_args()

video = args.video or os.path.join(args.projeto, "saida", "final.mp4")
if not os.path.exists(video):
    erro(f"vídeo não encontrado: {video}")
from faster_whisper import WhisperModel

a = carregar_audio(video)
m = WhisperModel(args.modelo, device="cpu", compute_type="int8")
segs, _ = m.transcribe(a, language=args.idioma, word_timestamps=True, vad_filter=False,
                       condition_on_previous_text=False, beam_size=5)
ouvidas = [(w.word.strip(), w.start, w.end) for sg in segs for w in sg.words]
texto = " ".join(w for w, _, _ in ouvidas).lower()
inventadas = [x for x in ALUCINACOES if x in texto]

norm = normalizador(args.idioma, carregar_extras(args.projeto))
roteiro = [norm(w["p"]) for c in ler_roteiro(os.path.join(args.projeto, "roteiro.txt")) for w in c["palavras"]]
validas = [(norm(w), e) for w, _, e in ouvidas if norm(w)]
ouv = [w for w, _ in validas]
sm = difflib.SequenceMatcher(None, roteiro, ouv, autojunk=False)
blocos = [b for b in sm.get_matching_blocks() if b.size]
iguais = sum(b.size for b in blocos)
pct = 100 * iguais / max(1, len(roteiro))
dur = len(a) / 16000
# fim da fala = última palavra ouvida que casou com o roteiro (ignora frase inventada no fim)
fim_fala = validas[blocos[-1].b + blocos[-1].size - 1][1] if blocos else 0.0

print(f"roteiro {len(roteiro)} palavras | ouvidas {len(ouv)} | iguais na ordem {iguais} ({pct:.1f}%)")
print(f"últimas ouvidas: {' '.join(w for w, _, _ in ouvidas[-6:])}")
print(f"fim da fala {fim_fala:.2f} s | fim do vídeo {dur:.2f} s | folga {dur - fim_fala:.2f} s")
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag != "equal":
        print(f"  {tag}: {roteiro[i1:i2]} → {ouv[j1:j2]}")
if inventadas:
    print("provável texto inventado pelo Whisper (não está no áudio):", inventadas)
problemas = []
if pct < args.minimo:
    problemas.append(f"só {pct:.1f}% das palavras batem")
if dur - fim_fala < args.folga:
    problemas.append("a fala termina colada no fim do vídeo")
print("\nCONFERIR: " + "; ".join(problemas) if problemas else "\nOK")
print("Diferenças pequenas (acentos, números, nomes próprios) costumam ser do Whisper, não do vídeo.\n"
      "Na dúvida, ouça o trecho no player.")
sys.exit(1 if problemas else 0)
