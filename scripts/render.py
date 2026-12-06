"""Render do vídeo, quadro a quadro, com o mesmo index.html da prévia (Playwright + Chromium → ffmpeg).

    python scripts/render.py <projeto> [--processos 2] [--de 0 --ate 5] [--saida saida/video_mudo.mp4]

Abre <projeto>/index.html?render=1 (o player entra em modo de render: só o palco, em tamanho real),
chama window.renderAt(t, {legenda:true}) para cada quadro, fotografa o palco e envia ao ffmpeg.
Sai sem som; o áudio entra em montar.py.

Requisitos: pip install playwright && python -m playwright install chromium (≈150 MB, uma vez).
Para usar navegadores já baixados em outra pasta: variável PLAYWRIGHT_BROWSERS_PATH.
"""
import argparse
import os
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import erro, exigir_ffmpeg, ler_timeline


def trecho(job):
    url, q0, q1, fps, arquivo, fmt, crf, preset = job
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        nav = pw.chromium.launch()
        pag = nav.new_page(device_scale_factor=1)
        pag.goto(url)
        pag.wait_for_function("window.__playerPronto", timeout=60000)
        info = pag.evaluate("window.__playerPronto")
        W, H = info["largura"], info["altura"]
        pag.set_viewport_size({"width": W, "height": H})
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(fps),
                               "-i", "-", "-c:v", "libx264", "-crf", str(crf), "-preset", preset,
                               "-pix_fmt", "yuv420p", "-r", str(fps), arquivo], stdin=subprocess.PIPE)
        erros = []
        pag.on("pageerror", lambda e: erros.append(str(e)))
        t0, passo = time.time(), max(1, (q1 - q0) // 10)
        for q in range(q0, q1):
            pag.evaluate("t => window.renderAt(t, {legenda: true})", q / fps)
            img = pag.screenshot(clip={"x": 0, "y": 0, "width": W, "height": H}, type=fmt,
                                 **({"quality": 95} if fmt == "jpeg" else {}))
            ff.stdin.write(img)
            if erros:
                ff.stdin.close(); ff.wait(); nav.close()
                raise RuntimeError(f"erro na página no quadro {q}: {erros[0]}")
            if (q - q0) % passo == 0:
                print(f"  {os.path.basename(arquivo)}: quadro {q - q0}/{q1 - q0} ({time.time() - t0:.0f} s)", flush=True)
        ff.stdin.close()
        ff.wait()
        nav.close()
        if ff.returncode:
            raise RuntimeError("ffmpeg falhou")
    return arquivo


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("projeto")
    ap.add_argument("--saida", default=None, help="padrão: <projeto>/saida/video_mudo.mp4")
    ap.add_argument("--de", type=float, default=0.0, help="início em segundos (para testar um trecho)")
    ap.add_argument("--ate", type=float, default=None, help="fim em segundos")
    ap.add_argument("--processos", type=int, default=1, help="navegadores em paralelo (2 a 4 costuma render bem)")
    ap.add_argument("--formato", choices=["png", "jpeg"], default="png", help="png: sem perda; jpeg: mais rápido")
    ap.add_argument("--crf", type=int, default=18)
    ap.add_argument("--preset", default="veryfast")
    args = ap.parse_args()

    exigir_ffmpeg()
    try:
        import playwright  # noqa: F401
    except ImportError:
        erro("playwright não instalado: pip install playwright && python -m playwright install chromium")
    tl = ler_timeline(args.projeto)
    fps = tl["fps"]
    pagina = Path(args.projeto, "index.html").resolve()
    if not pagina.exists():
        erro(f"não achei {pagina}")
    url = pagina.as_uri() + "?render=1"
    saida = os.path.abspath(args.saida or os.path.join(args.projeto, "saida", "video_mudo.mp4"))
    os.makedirs(os.path.dirname(saida), exist_ok=True)
    q0 = int(round(args.de * fps))
    q1 = int(round((args.ate if args.ate is not None else tl["duracao"]) * fps))
    if q1 <= q0:
        erro("trecho vazio")
    k = max(1, min(args.processos, (q1 - q0) // fps or 1))
    limites = [q0 + (q1 - q0) * i // k for i in range(k + 1)]
    base = os.path.splitext(saida)[0]
    jobs = [(url, limites[i], limites[i + 1], fps, f"{base}.parte{i}.tmp.mp4" if k > 1 else saida + ".tmp.mp4",
             args.formato, args.crf, args.preset) for i in range(k)]
    print(f"render de {(q1 - q0) / fps:.1f} s ({q1 - q0} quadros) em {k} processo(s)...", flush=True)
    t0 = time.time()
    if k == 1:
        trecho(jobs[0])
        os.replace(saida + ".tmp.mp4", saida)
    else:
        with Pool(k) as pool:
            partes = pool.map(trecho, jobs)
        lista = base + ".lista.txt"
        with open(lista, "w", encoding="utf-8") as f:
            for p in partes:
                f.write(f"file '{p}'\n".replace("\\", "/"))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lista,
                        "-c", "copy", saida], check=True)
        for p in partes + [lista]:
            os.remove(p)
    print(f"pronto: {saida} ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
