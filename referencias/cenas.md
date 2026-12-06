# Cenas por código

## O contrato

```js
window.renderAt = (t, op = {}) => { /* desenha o quadro do tempo t */ };
Player.montar({ palco: '#palco', timeline: window.TIMELINE, renderAt: window.renderAt, audio: 'audio/previa.wav' });
```

- `t` em segundos do vídeo. `op.legenda` diz se a legenda deve ser desenhada (o player permite esconder).
- **Determinismo**: o mesmo `t` sempre produz a mesma imagem. O render chama `renderAt` fora de ordem e
  em vários processos ao mesmo tempo. Proibido: `Date.now()`, `performance.now()`, `Math.random()`,
  variáveis que acumulam entre chamadas, animações CSS/SMIL, `requestAnimationFrame` dentro da cena.
  Aleatório repetível: `const r = Player.mat.rng(42); r()` (crie dentro de `renderAt` ou uma vez no
  carregamento, para posições fixas).
- Tudo que vai para o vídeo fica dentro de `#palco` (largura × altura do vídeo, padrão 1080×1920).
  O player escala o palco para caber na janela; o render usa o tamanho real.

## Tecnologias de desenho

| Opção | Bom para | Cuidados |
|---|---|---|
| SVG (padrão) | formas vetoriais, personagens, texto, câmera com `transform` | milhares de elementos pesam; prefira atualizar atributos a recriar nós |
| Canvas 2D | partículas, texturas, chuva, ruído, muitos objetos | desenhe tudo a cada quadro; `ctx.setTransform` para câmera |
| WebGL | shaders, efeitos de luz | mais código; garanta `preserveDrawingBuffer: true` |
| Camadas HTML/CSS | fundos com gradiente, máscaras, `filter` | só propriedades definidas por `t` (nada de `transition`/`animation`) |

Podem coexistir no mesmo palco, empilhados com `position:absolute`.

## Tempo preso à fala

```js
const { T, Tf, C, legendaEm } = Player.tempos(TL);
T('s2', 'ladeira')       // início da palavra (1ª ocorrência na cena s2)
T('s2', 'passo', 2)      // 2ª ocorrência
Tf('s3', 'fechada')      // fim da palavra
C.s3.inicio, C.s3.fim    // limites da cena
TL.planos                // cortes de câmera, na ordem das barras do roteiro
```

Escreva as animações como janelas relativas: `ease((t - T('s3','porta')) / 0.6)`. Quando a narração real
substituir a estimada, as ações continuam no lugar certo.

Se a fala real ficar mais rápida que a estimada, ações longas podem não caber. Use durações relativas ao
espaço disponível: `const d = Math.max(0.9, T('s4','cabo') - C.s4.inicio)`.

## Câmera

Um grupo `#cam` com `translate(W/2,H/2) scale(z) translate(-cx,-cy)` cobre aproximação, recuo e
panorâmica. Uma função `camAt(t)` devolve `{cx, cy, z}` por plano. Corte seco nos tempos de `TL.planos`;
movimento suave dentro do plano com `ease`. Legenda e vinheta ficam fora de `#cam`.

## Personagens

- Monte cada personagem como grupo com a origem nos pés: mover = um `translate`.
- Partes articuladas (cabeça, braços) em subgrupos com `rotate(ângulo cx cy)` no ponto do pivô.
- Reaproveite: uma função que cria o personagem e outra que aplica a pose do tempo `t`.
- Piscar, respirar e balançar também dependem só de `t` (ex.: `(t % 3.7) < .12`).

## Fontes e recursos

- `@font-face` com arquivo local na pasta do projeto. Só fontes com licença que permita incorporar e
  distribuir (ex.: SIL Open Font License); guarde a licença junto.
- O player e o render esperam `document.fonts.ready` antes do primeiro quadro.
- Imagens: carregue antes de montar o player (ou use `<image href>` em SVG com arquivos locais).

## Desempenho

- Atualize atributos de elementos criados uma vez; evite `innerHTML` grande por quadro.
- Filtros SVG (`feGaussianBlur`, `feTurbulence`) custam caro em tela cheia: prefira gradientes.
- Se a prévia engasgar, o render não sofre (ele espera cada quadro), mas a revisão fica pior.
