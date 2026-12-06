"""Funções compartilhadas pelos scripts: roteiro, áudio via ffmpeg, normalização de palavras e timeline."""
import json
import os
import re
import shutil
import subprocess
import sys

import numpy as np

SR_ANALISE = 16000
TAG = re.compile(r"\[[^\]]*\]")          # tags de narração, ex.: [pause], [softly]
EXTS_AUDIO = (".wav", ".mp3", ".m4a", ".flac", ".ogg", ".aac")

# Números escritos como dígitos pelo Whisper → palavra, para casar com o roteiro.
NUMEROS = {
    "pt": {"0": "zero", "1": "um", "2": "dois", "3": "três", "4": "quatro", "5": "cinco", "6": "seis", "7": "sete",
           "8": "oito", "9": "nove", "10": "dez", "11": "onze", "12": "doze", "13": "treze", "14": "catorze",
           "15": "quinze", "16": "dezesseis", "17": "dezessete", "18": "dezoito", "19": "dezenove", "20": "vinte",
           "30": "trinta", "40": "quarenta", "50": "cinquenta", "60": "sessenta", "70": "setenta", "80": "oitenta",
           "90": "noventa", "100": "cem"},
    "en": {"0": "zero", "1": "one", "2": "two", "3": "three", "4": "four", "5": "five", "6": "six", "7": "seven",
           "8": "eight", "9": "nine", "10": "ten", "11": "eleven", "12": "twelve", "13": "thirteen", "14": "fourteen",
           "15": "fifteen", "16": "sixteen", "17": "seventeen", "18": "eighteen", "19": "nineteen", "20": "twenty",
           "30": "thirty", "40": "forty", "50": "fifty", "60": "sixty", "70": "seventy", "80": "eighty",
           "90": "ninety", "100": "hundred"},
}

# Frases que o Whisper costuma inventar em trechos de chiado, música ou silêncio longo.
ALUCINACOES = ["amara.org", "legendas pela comunidade", "subtitles by", "obrigado por assistir",
               "thanks for watching", "inscreva-se"]


def erro(msg):
    print("ERRO:", msg, file=sys.stderr)
    sys.exit(1)


def exigir_ffmpeg():
    if not shutil.which("ffmpeg"):
        erro("ffmpeg não encontrado no PATH. Instale e tente de novo.")


def limpa(w):
    """minúsculas, só letras e dígitos (com acentos)."""
    return re.sub(r"[\W_]", "", w.lower())


def normalizador(idioma="pt", extras=None):
    tabela = dict(NUMEROS.get(idioma, {}))
    if extras:
        tabela.update({limpa(k): v for k, v in extras.items()})
    return lambda w: tabela.get(limpa(w), limpa(w))


def carregar_extras(projeto):
    """projeto/numeros.json opcional: {"dr": "doutor", "2º": "segundo"} para casar abreviações com a fala."""
    p = os.path.join(projeto, "numeros.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def ler_roteiro(caminho):
    """Formato:
        ## s1 | Nome da cena        ← começa uma cena (id | nome)
        Texto falado. [pause] Tags entre colchetes são ignoradas.
        Uma barra / marca um corte de câmera antes da palavra seguinte.
        // comentário
    Retorna [{id, nome, palavras: [{p, corte}]}]."""
    if not os.path.exists(caminho):
        erro(f"roteiro não encontrado: {caminho}")
    cenas = []
    for linha in open(caminho, encoding="utf-8-sig"):
        s = linha.strip()
        if not s or s.startswith("//"):
            continue
        if s.startswith("## "):
            sid, _, nome = s[3:].partition("|")
            cenas.append({"id": sid.strip(), "nome": nome.strip(), "palavras": []})
            continue
        if s.startswith("#"):
            continue
        if not cenas:
            cenas.append({"id": "s1", "nome": "", "palavras": []})
        corte = False
        for tok in TAG.sub(" ", s).split():
            if tok == "/":
                corte = True
                continue
            if not limpa(tok):
                continue
            cenas[-1]["palavras"].append({"p": tok, "corte": corte})
            corte = False
    ids = [c["id"] for c in cenas]
    if len(ids) != len(set(ids)):
        erro("há ids de cena repetidos no roteiro")
    vazias = [c["id"] for c in cenas if not c["palavras"]]
    if vazias:
        erro(f"cenas sem texto: {vazias}")
    return cenas


def achar_narracao(projeto):
    pasta = os.path.join(projeto, "audio")
    for ext in EXTS_AUDIO:
        p = os.path.join(pasta, "narracao" + ext)
        if os.path.exists(p):
            return p
    return None


def carregar_audio(caminho, sr=SR_ANALISE):
    """Decodifica qualquer formato com ffmpeg → float32 mono. (Evita ler mp3 por outras bibliotecas.)"""
    exigir_ffmpeg()
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", caminho, "-vn", "-ac", "1", "-ar", str(sr),
                          "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0


def silencios(caminho, ruido_db=-38, minimo=0.35):
    """Trechos de silêncio reais (ffmpeg silencedetect) → [(inicio, fim)]."""
    exigir_ffmpeg()
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", caminho, "-af",
                          f"silencedetect=noise={ruido_db}dB:d={minimo}", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    ini = [float(v) for v in re.findall(r"silence_start: ([\d.]+)", err)]
    fim = [float(v) for v in re.findall(r"silence_end: ([\d.]+)", err)]
    return list(zip(ini, fim))


def salvar_wav(caminho, y, sr):
    import wave
    pcm = (np.clip(y, -1, 1) * 32767).astype(np.int16)
    with wave.open(caminho, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def ler_timeline(projeto):
    p = os.path.join(projeto, "audio", "timeline.json")
    if not os.path.exists(p):
        erro("audio/timeline.json não existe. Rode antes: python scripts/alinhar.py <projeto> [--estimar]")
    return json.load(open(p, encoding="utf-8"))


def escrever_timeline(projeto, tl):
    os.makedirs(os.path.join(projeto, "audio"), exist_ok=True)
    with open(os.path.join(projeto, "audio", "timeline.json"), "w", encoding="utf-8") as f:
        json.dump(tl, f, ensure_ascii=False, indent=1)
    # o navegador não lê JSON via file:// com fetch; por isso a mesma timeline vai também como script
    with open(os.path.join(projeto, "timeline.js"), "w", encoding="utf-8") as f:
        f.write("// Gerado por scripts/alinhar.py. Não edite à mão: rode o script de novo.\n")
        f.write("window.TIMELINE = ")
        json.dump(tl, f, ensure_ascii=False, indent=1)
        f.write(";\n")


def mixar_previa(projeto, tl, volume_ambiente=0.55):
    """audio/previa.wav: narração deslocada pelo respiro inicial + ambiente (se houver), com a duração do vídeo.
    É o áudio que o player toca na prévia; o vídeo final usa a mesma mistura (montar.py)."""
    narr = achar_narracao(projeto)
    amb = os.path.join(projeto, "audio", "ambiente.wav")
    saida = os.path.join(projeto, "audio", "previa.wav")
    filtro, entradas, rotulos = [], [], []
    if narr:
        entradas += ["-i", narr]
        d = int(round(tl["respiro"]["inicio"] * 1000))
        filtro.append(f"[{len(rotulos)}:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={d}:all=1[n]")
        rotulos.append("[n]")
    if os.path.exists(amb):
        entradas += ["-i", amb]
        filtro.append(f"[{len(rotulos)}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={volume_ambiente}[b]")
        rotulos.append("[b]")
    if not rotulos:
        return None
    juntar = f"amix=inputs={len(rotulos)}:normalize=0:duration=longest," if len(rotulos) > 1 else ""
    fc = ";".join(filtro) + ";" + "".join(rotulos) + juntar + "alimiter=limit=0.95,apad[out]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *entradas, "-filter_complex", fc, "-map", "[out]",
                    "-t", f"{tl['duracao']:.3f}", "-ar", "48000", saida], check=True)
    return saida
