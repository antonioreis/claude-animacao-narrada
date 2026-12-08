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
| Opções | velocidade 0,25× a 2×, sem som, legenda, área segura, tela cheia, posição dos controles |
| Controles | abaixo do vídeo, ao lado ou automático (ao lado em telas com 860 px ou mais); a escolha fica guardada no navegador |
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
| D | controles abaixo / ao lado / automático |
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
  areaSegura: [{ x, y, w, h, rotulo }],   // zonas cobertas pelas redes (padrão: medidas do Reels, ver "Área segura")
  nota: 'texto curto abaixo dos controles',
  fundoPagina: true,               // false = não mexe no <body>
  disposicao: 'abaixo'             // 'abaixo' | 'lado' | 'auto' (padrão); o botão Controles e a tecla D trocam
});
pl.seek(12.5); pl.play(); pl.pause(); pl.tempo(); pl.cena();
```

## Modo de render

Com `?render=1` na URL, `Player.montar` não cria interface: deixa o palco em tamanho real no canto da
página, espera as fontes, desenha o quadro 0 e publica `window.__playerPronto = {largura, altura, duracao, fps}`.
É o que `render.py` usa.

## Área segura

As zonas padrão foram medidas num print do Instagram Reels (celular 1080×2340, vídeo 9:16 com legenda),
em frações do quadro:

| Zona | Posição | O que cobre |
|---|---|---|
| Barra do topo | 0 a 6,5% da altura | "+", Reels, Amigos |
| Botões | da metade (51%) para baixo, últimos 15,2% da largura | curtir, comentar, repostar, enviar, salvar, menu |
| Perfil e descrição | últimos 16,9% da altura, fora da coluna de botões | foto, nome, Seguir, descrição, "Seguido(a) por" |
| Laterais | 3,7% de cada lado | cortadas em celulares altos: o vídeo é ampliado para preencher a tela |

O texto importante (legenda queimada no vídeo) deve terminar acima de 83% da altura. Cada rede muda isso
com o tempo; passe `areaSegura: [{x, y, w, h, rotulo}]` para outra medida.

## Posição dos controles

Com os controles **abaixo**, eles ficam mais largos e compactos (cenas numa linha que rola de lado, opções
juntas) e o vídeo ocupa pelo menos 58% da altura da janela; o que sobrar dos controles rola com a página.
**Ao lado** é o layout antigo para telas largas. **Automático** escolhe pelo tamanho da janela.
