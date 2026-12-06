# Render

## Como funciona

`render.py` abre `index.html?render=1` no Chromium do Playwright. Para cada quadro `q`, chama
`renderAt(q / fps, {legenda: true})`, tira uma captura do palco (PNG) e envia pela entrada padrão ao
ffmpeg (`image2pipe` → libx264, `crf 18`, `veryfast`, `yuv420p`). O vídeo sai sem som.

Com `--processos N`, o intervalo é dividido em N partes, cada uma num navegador próprio. As partes são
unidas com o concat demuxer (`-c copy`, sem recodificar). Por isso o determinismo de `renderAt` é
obrigatório.

## Comandos

```bash
python scripts/render.py meu-video --de 10 --ate 14          # teste de um trecho
python scripts/render.py meu-video --processos 2             # vídeo inteiro
python scripts/render.py meu-video --processos 4 --formato jpeg   # mais rápido, com perda mínima
```

Referência de velocidade: cena SVG simples em 1080×1920, ≈4 quadros/s por processo numa CPU comum
(30 s de vídeo ≈ 2 min com 2 processos). Canvas e filtros mudam muito esse número.

## Antes do render completo

1. Renderize 3 a 4 segundos da cena mais carregada e olhe os quadros:
   `ffmpeg -ss 2 -i saida/video_mudo.mp4 -frames:v 1 quadro.png`.
2. Compare com a prévia no mesmo tempo (tecla `P` no player copia o tempo exato).
3. Diferença entre prévia e render costuma ser: fonte não carregada, algo dependente de tempo real,
   ou elemento fora do `#palco`.

## Erros comuns

| Sintoma | Causa |
|---|---|
| `Executable doesn't exist` | falta `python -m playwright install chromium` (ou `PLAYWRIGHT_BROWSERS_PATH` apontando para outra pasta) |
| espera 60 s e falha | a página não chegou a `__playerPronto`: erro de JS antes do `Player.montar` (abra no navegador e veja o console) |
| `erro na página no quadro N` | exceção dentro de `renderAt` naquele tempo; o script mostra a mensagem |
| quadros iguais | `renderAt` não usa o `t` recebido (ex.: lê um relógio) |
| vídeo com tamanho errado | `largura`/`altura` do `Player.montar` diferentes do palco desenhado |

## Formatos

Outras proporções: defina `largura`/`altura` no `Player.montar` e o `viewBox`/tamanho do palco.
Outra taxa de quadros: `alinhar.py --fps 24` (vai para a timeline e para o render).
