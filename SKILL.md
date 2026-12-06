---
name: animacao-narrada
description: Cria vídeos animados e narrados com arte desenhada por código (SVG/Canvas em HTML), legenda palavra a palavra sincronizada com a narração real, prévia ao vivo no navegador e render quadro a quadro para MP4. Use quando o pedido for um vídeo animado com voz (história, explicação, série curta, formato vertical para redes ou horizontal), quando alguém quiser aprender a fazer esse tipo de vídeo ou pedir para ser guiado até o primeiro episódio, ou para ajustar cenas, sincronia, legendas, som ou render de um projeto desses.
---

# Animação narrada

Pipeline para vídeos animados e narrados feitos inteiramente por código. A mesma página HTML serve para
ver a cena ao vivo (prévia) e para gerar o vídeo final (render), então o que se aprova no navegador é o
que sai no MP4.

```
roteiro.txt ──► narração (TTS ou voz gravada) ──► transcrever.py ──► alinhar.py ──► timeline.js
                                                                                   │
index.html (renderAt) ◄──────────── prévia no navegador (player.js) ◄─────────────┘
      │
      └──► ambiente.py ──► render.py ──► montar.py ──► verificar.py ──► final.mp4
```

## Iniciantes: modo guiado

Se a pessoa nunca fez um vídeo assim, pedir para ser guiada ou chegar com o prompt de início do README,
siga `referencias/guia-iniciante.md`. Ele começa pela etapa 0 (instalar a skill pelo link do
repositório, ou só ler, conforme o app) e leva, uma etapa por vez, até o primeiro episódio pronto.
Sempre com a opção gratuita primeiro e algo para ela ver ao fim de cada etapa.

## Antes de começar: o estilo é do usuário

Não existe estilo padrão. Antes de desenhar, pergunte (ou confirme) com o usuário:
formato (9:16, 16:9, 1:1), estilo visual, paleta, tipografia, ritmo de câmera, estilo de legenda e voz.
Se ele não tiver preferência ou quiser aprender, ofereça o **estilo básico** de `exemplos/estilo-basico`
como ponto de partida e deixe claro que é só um exemplo. Detalhes em `referencias/estilo.md`.

## Fluxo de trabalho

1. **Projeto**: `python scripts/novo_projeto.py <pasta>` copia o modelo (`modelos/projeto`) e o player.
2. **Roteiro** em `roteiro.txt`: cenas com `## id | nome`, cortes de câmera com ` / `, tags de narração
   entre colchetes (ignoradas na legenda). Formato completo em `referencias/pipeline.md`.
3. **Timeline estimada**: `python scripts/alinhar.py <pasta> --estimar --bipes`. Permite desenhar e
   aprovar as cenas antes de gastar com narração.
4. **Cenas** em `index.html`, dentro de `window.renderAt(t, op)`. Regras em `referencias/cenas.md`.
   Prenda cada ação a uma palavra com `T('s2', 'palavra')`, nunca a um segundo fixo: assim a cena
   continua certa quando a narração real chegar.
5. **Prévia**: o usuário abre `index.html` no navegador (arquivo local) e revisa com o player
   (`referencias/player.md`). O botão "Copiar ponto" gera uma referência exata (cena, tempo, quadro,
   palavra) para ele colar no pedido de correção.
6. **Narração**: ver `referencias/narracao.md`. Um take só, com o roteiro inteiro. Serviço pago: estime o
   custo e peça confirmação antes de gerar; nunca regenere sem o usuário pedir. Guarde o arquivo original.
7. **Tempos reais**: `transcrever.py` (Whisper local) e depois `alinhar.py` sem `--estimar`.
   Confira a lista de palavras interpoladas que o script imprime. Detalhes em `referencias/sincronia.md`.
8. **Som**: `som.json` + `python scripts/ambiente.py <pasta>` (`referencias/som.md`).
9. **Render**: teste um trecho (`--de 10 --ate 14`), olhe os quadros, depois o vídeo inteiro com
   `--processos 2` ou mais (`referencias/render.md`).
10. **Montagem**: `python scripts/montar.py <pasta>`.
11. **Verificação obrigatória**: `python scripts/verificar.py <pasta>` transcreve o vídeo pronto e
    compara com o roteiro (`referencias/verificacao.md`). Só entregue com "OK" ou com cada diferença
    explicada.

## Regras que evitam retrabalho

- `renderAt` depende só de `t`. Nada de `Date.now()`, `Math.random()` sem semente ou estado guardado
  entre quadros: o render pula de quadro em quadro e em paralelo. Use `Player.mat.rng(semente)`.
- O texto da legenda vem do roteiro; o tempo vem do áudio. Nunca use o texto do Whisper na tela.
- Corte de cena no meio do silêncio, nunca na borda de uma palavra. O último trecho nunca é aparado.
- Antes do render completo, olhe quadros cheios (as cenas com mais elementos) e a área segura (`G`).
- Ferramenta local primeiro: Whisper local para tempos, ffmpeg para silêncios, numpy para som.
  Serviço externo só onde não houver alternativa local razoável, e com o custo informado antes.
- Fontes, imagens e sons de terceiros só com licença que permita o uso; guarde a licença no projeto.
- Problemas conhecidos e soluções: `referencias/armadilhas.md`. Leia antes de depurar.

## Requisitos

Python 3.10+, `pip install -r requirements.txt`, `python -m playwright install chromium`, ffmpeg no PATH.
O modelo do Whisper é baixado na primeira transcrição (small ≈ 480 MB).
