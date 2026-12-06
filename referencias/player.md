# Player de prévia

`player/player.js`, sem dependências. Abra o `index.html` direto do disco (duplo clique). Não precisa de
servidor.

## Controles

| Área | O que faz |
|---|---|
| Linha do tempo | faixas = cenas; traços = cortes de câmera; arraste para buscar; ao passar o mouse mostra tempo e cena |
| Botões de cena | nome e duração de cada cena; a atual fica destacada |
| Agora | cena atual e o bloco de legenda com a palavra dita em destaque |
| Transporte | ⏮ cena anterior · ⟲ recomeçar a cena · −5 s · ‹ quadro · Tocar · quadro › · +5 s · ⏭ próxima cena |
| Tempo | tempo total, tempo dentro da cena e número do quadro |
| Repetir | nada · a cena · trecho A–B · tudo |
| Opções | velocidade 0,25× a 2×, sem som, legenda, área segura, tela cheia |
| Copiar ponto | copia `cena 3 (A porta) · 14,59 s · +2,59 s · quadro 438 · palavra "porta"` |

A posição fica na URL (`#t=42.30`): ao recarregar a página depois de editar, volta ao mesmo ponto.
`#cena=3` abre no começo da cena 3.

## Atalhos

| Tecla | Ação |
|---|---|
| Espaço, K | tocar / pausar |
| ← → | −5 s / +5 s |
| , . | quadro anterior / próximo |
| [ ] | cena anterior / próxima |
| 1 … 9 | ir para a cena |
| R | recomeçar a cena |
| Home, End | início / fim |
| A, B | marcar início e fim do trecho (Esc limpa) |
| L | trocar o modo de repetir |
| − + | velocidade |
| M · C · G · F · P | sem som · legenda · área segura · tela cheia · copiar ponto |
| ?, H | lista de atalhos |

## API

```js
const pl = Player.montar({
  palco: '#palco',                 // elemento com tudo o que vai para o vídeo
  timeline: window.TIMELINE,       // ou duracao, fps, cenas, planos, palavras, legendas soltos
  renderAt: window.renderAt,
  audio: 'audio/previa.wav',       // opcional; quando toca, o áudio é o relógio
  largura: 1080, altura: 1920,     // padrão
  idioma: 'pt',                    // 'pt' | 'en' (textos em Player.textos)
  tema: { fundo, texto, apagado, botao, borda, destaque, escuro },   // cores da interface
  areaSegura: [{ x, y, w, h, rotulo }],   // zonas cobertas pelas redes (padrão: topo, base, lateral direita)
  nota: 'texto curto abaixo dos controles',
  fundoPagina: true                // false = não mexe no <body>
});
pl.seek(12.5); pl.play(); pl.pause(); pl.tempo(); pl.cena();
```

## Modo de render

Com `?render=1` na URL, `Player.montar` não cria interface: deixa o palco em tamanho real no canto da
página, espera as fontes, desenha o quadro 0 e publica `window.__playerPronto = {largura, altura, duracao, fps}`.
É o que `render.py` usa.

## Área segura

As zonas padrão são aproximadas: barra superior (11% da altura), legenda e botões na base (20%) e coluna
de ações à direita. Cada rede muda isso com o tempo; ajuste `areaSegura` se precisar de precisão.
