# Sincronia com a narração

## 1. Tempo de cada palavra (`transcrever.py`)

faster-whisper local, `word_timestamps=True`, `condition_on_previous_text=False`, `vad_filter=False`.
O áudio entra como array (16 kHz mono float32) decodificado pelo ffmpeg.

| Modelo | Tamanho | Uso |
|---|---|---|
| tiny / base | 75–145 MB | testes rápidos |
| small | ≈480 MB | bom equilíbrio em CPU (padrão) |
| medium / large-v3 | 1,5–3 GB | sotaques difíceis, ruído; melhor com GPU (`--dispositivo cuda --precisao float16`) |

`--modelo` aceita nome (baixa na primeira vez) ou caminho de uma pasta já baixada. A variável de ambiente
`WHISPER_MODELO` define o padrão.

## 2. Casar roteiro e Whisper (`alinhar.py`)

O texto do Whisper erra acentos, nomes e números, e às vezes inventa frases. Por isso a legenda usa o
texto do roteiro, e do Whisper só o tempo:

1. Normaliza as duas listas (minúsculas, sem pontuação, dígitos → palavra: "2" → "dois").
   Abreviações próprias do projeto vão em `numeros.json` (`{"dr": "doutor"}`).
2. Alinhamento global por programação dinâmica (Needleman–Wunsch): semelhança de palavras por
   `difflib` (≥ 0,6 conta como par), lacuna = −0,6.
3. Palavras do roteiro sem par recebem tempo interpolado entre as vizinhas. O script lista quais foram;
   confira essas no player.
4. **Início colado na pausa**: o Whisper às vezes inclui o silêncio anterior no começo da palavra.
   O script mede a energia em janelas de 20 ms e, se a palavra começa com ≥ 0,16 s abaixo de −45 dB,
   empurra o início até a voz (> −40 dB).

## 3. Cortes de cena

- `ffmpeg silencedetect` (padrão `noise=-38dB:d=0.35`) lista os silêncios reais.
- Para cada troca de cena, escolhe o maior silêncio entre a última palavra de uma cena e a primeira da
  próxima e corta no **meio** dele. Ajusta fim/início dessas palavras às bordas do silêncio.
- Sem silêncio claro: corta no meio do intervalo entre as palavras e avisa.
- O último trecho nunca é aparado; a cena final ganha `--cauda` (1,2 s) de imagem.
- A primeira cena ganha `--respiro` (1,2 s) de imagem antes da primeira palavra.

Ajuste `--ruido` (ex.: −42) se a narração tiver ruído de fundo alto, ou `--silencio-min` se as pausas
entre cenas forem curtas.

## 4. Estimativa (`--estimar`)

Sem narração: ≈14 caracteres/s, +0,25 s após vírgula, +0,45 s após ponto, 0,9 s entre cenas.
`--ritmo 1.2` acelera. Serve para desenhar; os tempos reais vão mudar.

## Conferência

- O resumo do `alinhar.py` mostra início, fim e duração de cada cena e as palavras interpoladas.
- No player, repita cada cena (`L` → a cena) e veja se a palavra em destaque acompanha a voz.
- Diferença visível (≥ 2 quadros) em uma palavra: veja se ela foi interpolada; se foi, a causa costuma
  ser número, nome próprio ou abreviação (resolva com `numeros.json`).
